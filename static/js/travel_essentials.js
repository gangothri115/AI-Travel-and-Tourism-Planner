document.addEventListener("DOMContentLoaded", async () => {
  if (document.getElementById("travelEssentials")) return;

  let trip = {};
  try {
    trip = JSON.parse(sessionStorage.getItem("tripRequirements") || "{}");
  } catch (_) {}

  const destination = trip.destination || "your destination";
  const section = document.createElement("section");
  section.id = "travelEssentials";
  section.style.cssText = "background:white;border:1px solid #dce4f2;border-radius:18px;padding:24px;margin:25px 0;box-shadow:0 8px 25px #17255410";
  section.innerHTML = `
    <h2 style="color:#172554">🎒 Travel Essentials</h2>
    <p style="color:#64748b">Weather-based packing checklist for ${destination}</p>
    <div id="essentialWeather" style="padding:14px;background:#f3f6ff;border-radius:12px;margin:15px 0">Checking weather...</div>
    <div id="essentialCards" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px"></div>
  `;

  const weather = document.getElementById("weather-section");
  if (weather) weather.insertAdjacentElement("afterend", section);
  else document.querySelector("main")?.appendChild(section);

  const options = {
    cold: ["🧥 Warm jacket", "🧣 Scarf and gloves", "🧦 Woollen socks", "🧴 Moisturiser and lip balm", "👟 Closed shoes", "💊 Personal medicines"],
    hot: ["👕 Light cotton clothes", "🧴 Sunscreen SPF 30+", "🕶️ Sunglasses", "🧢 Cap or hat", "💧 Water bottle", "☂️ Sun umbrella"],
    rain: ["☂️ Umbrella", "🧥 Raincoat", "🥾 Waterproof footwear", "🎒 Waterproof bag cover", "📱 Waterproof phone pouch", "🧦 Extra socks"],
    normal: ["👕 Comfortable clothes", "👟 Walking shoes", "🪪 ID proof and tickets", "🔌 Charger and power bank", "🧼 Toiletries", "💊 Personal medicines"]
  };

  function display(type, message) {
    document.getElementById("essentialWeather").textContent = message;
    document.getElementById("essentialCards").innerHTML = options[type].map(item =>
      `<label style="padding:14px;background:#f7f9fd;border:1px solid #e5eaf3;border-radius:10px;display:flex;gap:10px;align-items:center">
      <input type="checkbox" style="width:17px;height:17px"> ${item}</label>`
    ).join("");
  }

  try {
    const response = await fetch(`/api/weather?destination=${encodeURIComponent(destination)}`);
    if (!response.ok) throw new Error("Weather unavailable");
    const data = await response.json();
    const all = JSON.stringify(data).toLowerCase();

    function findValue(obj, pattern) {
      if (!obj || typeof obj !== "object") return null;
      for (const [key, value] of Object.entries(obj)) {
        if (pattern.test(key) && typeof value === "number") return value;
        if (value && typeof value === "object") {
          const found = findValue(value, pattern);
          if (found !== null) return found;
        }
      }
      return null;
    }

    const temp = findValue(data, /^(temp|temperature|current_temp)$/i);
    if (/rain|shower|drizzle|thunderstorm/.test(all)) {
      display("rain", `🌧️ Rainy conditions in ${destination}. Pack rain protection.`);
    } else if (temp !== null && temp <= 18) {
      display("cold", `❄️ ${destination}: ${temp}°C — Cool weather. Keep warm.`);
    } else if (temp !== null && temp >= 30) {
      display("hot", `☀️ ${destination}: ${temp}°C — Hot weather. Stay hydrated.`);
    } else if (temp !== null) {
      display("normal", `🌤️ ${destination}: ${temp}°C — Moderate weather.`);
    } else {
      display("normal", `Weather details unavailable for ${destination}. General checklist:`);
    }
  } catch (_) {
    display("normal", `Weather unavailable for ${destination}. General travel checklist:`);
  }
});
