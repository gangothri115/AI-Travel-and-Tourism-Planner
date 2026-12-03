document.addEventListener("DOMContentLoaded", () => {
  const root = document.getElementById("liveJourneyApp");
  if (!root || !window.L) return;

  const read = key => { try { return JSON.parse(localStorage.getItem(key) || "[]"); } catch { return []; } };
  let trip = {};
  try { trip = JSON.parse(sessionStorage.getItem("tripRequirements") || "{}"); } catch {}
  const stops = read("selectedTripPlaces").filter(x => x && x.name);
  const destination = String(trip.destination || "").trim();
  const source = String(trip.from_location || "").trim();
  const names = stops.slice(0, 8).map(x => x.name);
  const allStops = [...names, destination].filter(Boolean);
  const $ = id => document.getElementById(id);
  let map, routeLine, userMarker, stopMarkers = [], gpsWatch = null;
  let routeData = null, nearby = [], activeFilter = "All", currentPosition = null;
  let completed = new Set();

  map = L.map("liveJourneyMap", { zoomControl: true }).setView([20.5937, 78.9629], 5);
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19, attribution: "&copy; OpenStreetMap contributors"
  }).addTo(map);

  function showStatus(message, error=false) {
    $("gpsStatus").textContent = message;
    $("gpsStatus").classList.toggle("gps-error", error);
  }
  function esc(s) {
    return String(s ?? "").replace(/[&<>"']/g, c => ({
      "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"
    })[c]);
  }
  function renderStops() {
    $("liveStopsList").innerHTML = allStops.map((name,i) =>
      `<li class="${completed.has(i) ? "stop-complete" : ""}">
        <span class="stop-number">${completed.has(i) ? "✓" : i+1}</span>
        <span>${esc(name)}</span>
        <button type="button" data-complete="${i}" aria-label="Mark stop reached">${completed.has(i) ? "Undo" : "Reached"}</button>
      </li>`).join("");
    const percent = allStops.length ? Math.round(completed.size / allStops.length * 100) : 0;
    $("liveProgressBar").style.width = percent + "%";
    $("liveProgressText").textContent = `${completed.size} of ${allStops.length} stops reached`;
    $("liveProgressBadge").textContent = percent === 100 ? "Completed" : (gpsWatch === null ? "Not started" : "GPS active");
  }
  $("liveStopsList").addEventListener("click", e => {
    const b = e.target.closest("[data-complete]");
    if (!b) return;
    const i = Number(b.dataset.complete);
    completed.has(i) ? completed.delete(i) : completed.add(i);
    renderStops();
  });
  renderStops();

  async function fetchRoute(lat, lon) {
    if (!destination) throw new Error("Please set a destination in your trip details.");
    const params = new URLSearchParams({to: destination});
    if (names.length) params.set("stops", names.join("|"));
    if (lat != null && lon != null) {
      params.set("from_lat", lat);
      params.set("from_lon", lon);
    } else if (source) params.set("from", source);
    else throw new Error("Starting location is missing. Start Live Journey to use GPS.");
    const response = await fetch("/api/routes?" + params);
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Could not calculate route.");
    routeData = data.routes?.[0];
    if (!routeData?.geometry?.coordinates?.length) throw new Error("Route map geometry is unavailable.");
    drawRoute(routeData.geometry.coordinates);
    loadNearby(routeData.geometry.coordinates);
  }
  function drawRoute(coords) {
    const latlngs = coords.map(c => [c[1], c[0]]);
    if (routeLine) map.removeLayer(routeLine);
    routeLine = L.polyline(latlngs, {color:"#2563eb",weight:6,opacity:.85}).addTo(map);
    stopMarkers.forEach(m => map.removeLayer(m));
    stopMarkers = [];
    map.fitBounds(routeLine.getBounds(), {padding:[25,25]});
  }
  async function loadNearby(coords) {
    $("liveNearbyList").textContent = "Searching for services along your route…";
    try {
      const r = await fetch("/api/route-nearby", {
        method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({coordinates:coords})
      });
      const d = await r.json();
      nearby = d.places || [];
      nearby.forEach(p => {
        const color = p.type === "Petrol bunk" ? "#d97706" : p.type === "Hotel" ? "#0d9488" : "#7c3aed";
        L.circleMarker([p.latitude,p.longitude], {radius:7,color,fillColor:color,fillOpacity:.9})
          .addTo(map).bindPopup(`<b>${esc(p.name)}</b><br>${esc(p.type)}<br><a target="_blank" rel="noopener" href="${esc(p.map_url)}">Directions</a>`);
      });
      renderNearby();
    } catch {
      $("liveNearbyList").textContent = "Nearby service search is temporarily unavailable.";
    }
  }
  function renderNearby() {
    const list = nearby.filter(p => activeFilter === "All" || p.type === activeFilter);
    $("liveNearbyList").innerHTML = list.length ? list.map(p =>
      `<article class="live-nearby-card">
        <div><b>${esc(p.name)}</b><small>${esc(p.type)}${p.address ? " · "+esc(p.address) : ""}</small></div>
        <a href="${esc(p.map_url)}" target="_blank" rel="noopener">Go ↗</a>
      </article>`).join("") : "<p>No matching services found along this route.</p>";
  }
  document.querySelectorAll(".live-filter").forEach(b => b.addEventListener("click", () => {
    document.querySelectorAll(".live-filter").forEach(x => x.classList.remove("active"));
    b.classList.add("active"); activeFilter = b.dataset.kind; renderNearby();
  }));

  async function updateGPS(position) {
    currentPosition = position;
    const lat = position.coords.latitude, lon = position.coords.longitude;
    if (!userMarker) {
      userMarker = L.circleMarker([lat,lon], {radius:10,color:"#fff",weight:3,fillColor:"#2563eb",fillOpacity:1}).addTo(map).bindPopup("Your current location");
    } else userMarker.setLatLng([lat,lon]);
    showStatus(`GPS active · Accuracy ±${Math.round(position.coords.accuracy)} m`);
    if (!routeLine) {
      try { await fetchRoute(lat,lon); }
      catch(e) { showStatus(e.message,true); }
    }
    const latlngs = routeLine?.getLatLngs() || [];
    if (latlngs.length) {
      let best = Infinity, index = 0;
      latlngs.forEach((p,i) => {
        const d = map.distance([lat,lon],p);
        if (d < best) { best=d; index=i; }
      });
      const progress = Math.round(index / Math.max(1,latlngs.length-1) * 100);
      $("liveProgressText").textContent = `You are near ${progress}% of the mapped route · ${Math.round(best)} m from route`;
      if (best < 250) map.panTo([lat,lon], {animate:true});
    }
  }
  $("startLiveJourney").addEventListener("click", () => {
    if (!navigator.geolocation) return showStatus("Geolocation is not supported by this browser.",true);
    if (gpsWatch !== null) navigator.geolocation.clearWatch(gpsWatch);
    routeLine = null;
    showStatus("Requesting your current location…");
    gpsWatch = navigator.geolocation.watchPosition(updateGPS, err => {
      showStatus(err.code === 1 ? "Location permission denied. Allow location access in browser settings." : "Unable to get GPS location. Check device location settings.",true);
    }, {enableHighAccuracy:true, maximumAge:3000, timeout:20000});
    $("stopLiveJourney").disabled = false;
    $("liveProgressBadge").textContent = "Starting…";
  });
  $("stopLiveJourney").addEventListener("click", () => {
    if (gpsWatch !== null) navigator.geolocation.clearWatch(gpsWatch);
    gpsWatch = null; $("stopLiveJourney").disabled = true;
    showStatus("GPS tracking paused."); $("liveProgressBadge").textContent = "Paused";
  });
  $("openGoogleMaps").addEventListener("click", () => {
    const params = new URLSearchParams({api:"1",destination,travelmode:"driving",dir_action:"navigate"});
    if (currentPosition) params.set("origin", `${currentPosition.coords.latitude},${currentPosition.coords.longitude}`);
    if (names.length) params.set("waypoints",names.join("|"));
    window.open("https://www.google.com/maps/dir/?"+params.toString(),"_blank","noopener");
  });

  if (source && destination) {
    fetchRoute(null,null).catch(e => showStatus(e.message,true));
  } else {
    showStatus("Set your starting location and destination, then start GPS navigation.");
  }
});
