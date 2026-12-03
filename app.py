from flask import Flask, render_template, request, jsonify
import requests

from app.routes.chat import chat_bp
from app.routes.favorite_routes import favorite_bp

from app.routes.place_routes import place_bp


app = Flask(__name__)


# -----------------------------------------
# REGISTER CHAT ROUTES
# -----------------------------------------

app.register_blueprint(chat_bp)
app.register_blueprint(
    favorite_bp
)
app.register_blueprint(place_bp)

@app.route("/itinerary")
def itinerary():
    return render_template("itinerary.html")


# -----------------------------------------
# HOME PAGE
# -----------------------------------------

@app.route("/profile")
def profile():
    return render_template("profile.html")


@app.route("/")
def home():

    return render_template("home.html")



# -----------------------------------------
# WEATHER API (Open-Meteo; no API key)
# -----------------------------------------

_GEOCODE_CACHE = {}

def geocode_india(place):
    """Resolve a place in India, preferring Open-Meteo and falling back to Nominatim."""
    key = str(place or "").strip().casefold()
    if not key:
        return None
    if key in _GEOCODE_CACHE:
        return _GEOCODE_CACHE[key]

    # Open-Meteo geocoder
    try:
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": place, "count": 10, "language": "en", "format": "json"},
            timeout=(2, 5),
            headers={"User-Agent": "AITravelTourismStudentProject/1.0"}
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        india = [item for item in results if item.get("country_code") == "IN"]
        if india:
            result = india[0]
            _GEOCODE_CACHE[key] = result
            return result
    except requests.RequestException as error:
        print("OPEN-METEO GEOCODING ERROR:", error)

    # Nominatim fallback, explicitly restricted to India.
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": f"{place}, India", "format": "jsonv2", "limit": 5, "countrycodes": "in"},
            timeout=(2, 5),
            headers={"User-Agent": "AITravelTourismStudentProject/1.0 (educational project)"}
        )
        response.raise_for_status()
        results = response.json()
        if results:
            item = results[0]
            result = {
                "name": item.get("name") or place,
                "admin1": item.get("display_name", "").split(",")[-3].strip() if item.get("display_name") else "",
                "country": "India",
                "country_code": "IN",
                "latitude": float(item["lat"]),
                "longitude": float(item["lon"]),
            }
            _GEOCODE_CACHE[key] = result
            return result
    except (requests.RequestException, ValueError, KeyError) as error:
        print("NOMINATIM GEOCODING ERROR:", error)
    return None


@app.get("/api/weather")
def api_weather():
    destination = (request.args.get("destination") or "").strip()
    if not destination:
        return jsonify({"error": "Destination is required."}), 400

    allowed_days = {3, 5, 7, 10, 14, 16}
    try:
        forecast_days = int(request.args.get("days", 7))
    except (TypeError, ValueError):
        forecast_days = 7

    if forecast_days not in allowed_days:
        forecast_days = 7

    try:
        place = geocode_india(destination)
        if not place:
            return jsonify({"error": "Could not find this destination. Try a nearby city name."}), 404
        response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"], "longitude": place["longitude"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
                "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                "forecast_days": forecast_days, "timezone": "auto"
            }, timeout=15
        )
        response.raise_for_status()
        data = response.json()
        data["location"] = {"name": place.get("name"), "admin1": place.get("admin1"), "country": place.get("country")}
        return jsonify(data)
    except requests.RequestException:
        return jsonify({"error": "Weather service is temporarily unavailable. Please try again."}), 502


# -----------------------------------------
# ROUTE API (OSRM public demo server)
# -----------------------------------------

@app.get("/api/routes")
def api_routes():
    """Build a road route with turn-by-turn instructions and optional attraction stops."""
    origin = (request.args.get("from") or "").strip()
    destination = (request.args.get("to") or "").strip()
    stops_raw = (request.args.get("stops") or "").strip()
    lat_raw = request.args.get("from_lat")
    lon_raw = request.args.get("from_lon")
    gps_origin = False
    try:
        if lat_raw is not None and lon_raw is not None:
            start_point = {"latitude": float(lat_raw), "longitude": float(lon_raw)}
            if not (-90 <= start_point["latitude"] <= 90 and -180 <= start_point["longitude"] <= 180):
                raise ValueError()
            gps_origin = True
        else:
            start_point = None
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid GPS coordinates."}), 400

    if (not origin and not gps_origin) or not destination:
        return jsonify({"error": "Current location and destination are required."}), 400

    stop_names = [part.strip() for part in stops_raw.split("|") if part.strip()]
    # Keep requests bounded; OSRM demo service is not intended for bulk routing.
    stop_names = stop_names[:8]
    names = (["Your current location"] if gps_origin else [origin]) + stop_names + [destination]

    try:
        locations = []
        for index, name in enumerate(names):
            point = start_point if gps_origin and index == 0 else geocode_india(name)
            if not point:
                return jsonify({
                    "error": f"Could not locate '{name}'. Try a nearby city, town, or landmark name."
                }), 404
            locations.append(point)

        # Arrange selected stops geographically from origin toward destination.
        if len(locations) > 2:
            import math

            def point_distance(a, b):
                lat1, lon1 = math.radians(a["latitude"]), math.radians(a["longitude"])
                lat2, lon2 = math.radians(b["latitude"]), math.radians(b["longitude"])
                dlat, dlon = lat2 - lat1, lon2 - lon1
                h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
                return 6371 * 2 * math.asin(math.sqrt(h))

            remaining = list(zip(names[1:-1], locations[1:-1]))
            ordered_names, ordered_points = [], []
            current = locations[0]

            while remaining:
                nearest_index = min(
                    range(len(remaining)),
                    key=lambda i: point_distance(current, remaining[i][1])
                )
                name, point = remaining.pop(nearest_index)
                ordered_names.append(name)
                ordered_points.append(point)
                current = point

            names = [names[0]] + ordered_names + [names[-1]]
            locations = [locations[0]] + ordered_points + [locations[-1]]
            stop_names = ordered_names

        coords = ";".join(
            f"{point['longitude']},{point['latitude']}" for point in locations
        )
        response = requests.get(
            f"https://router.project-osrm.org/route/v1/driving/{coords}",
            params={
                "overview": "full",
                "geometries": "geojson",
                "steps": "true",
                "alternatives": "2" if len(locations) == 2 else "false",
                "continue_straight": "false",
            },
            timeout=(3, 12),
            headers={"User-Agent": "AITravelTourismStudentProject/1.0"}
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != "Ok" or not payload.get("routes"):
            return jsonify({"error": "No mapped driving route was found for this journey."}), 404

        output_routes = []
        for route in payload["routes"][:3]:
            legs = []
            for index, leg in enumerate(route.get("legs", [])):
                steps = []
                for step in leg.get("steps", []):
                    maneuver = step.get("maneuver") or {}
                    instruction = maneuver.get("type", "Continue").replace("_", " ").title()
                    modifier = maneuver.get("modifier")
                    if modifier:
                        instruction += " " + modifier
                    road = (step.get("name") or "").strip()
                    if road:
                        instruction += f" onto {road}"
                    steps.append({
                        "instruction": instruction,
                        "distance_text": f"{step.get('distance', 0)/1000:.2f} km",
                        "duration_text": f"{step.get('duration', 0)/60:.0f} min",
                    })
                legs.append({
                    "from": names[index],
                    "to": names[index + 1],
                    "distance_km": round(leg.get("distance", 0)/1000, 1),
                    "duration_min": round(leg.get("duration", 0)/60),
                    "steps": steps,
                })
            output_routes.append({
                "geometry": route.get("geometry"),
                "distance_km": round(route["distance"]/1000, 1),
                "duration_min": round(route["duration"]/60),
                "distance_text": f"{route['distance']/1000:.1f} km",
                "duration_text": f"{route['duration']/3600:.1f} hours",
                "legs": legs,
            })

        return jsonify({
            "from": names[0], "to": names[-1], "stops": stop_names,
            "waypoints": [
                {
                    "name": name,
                    "latitude": point["latitude"],
                    "longitude": point["longitude"]
                }
                for name, point in zip(names, locations)
            ],
            "routes": output_routes,
            "notice": ""
        })
    except requests.RequestException as error:
        print("ROUTE SERVICE ERROR:", error)
        return jsonify({"error": "The public routing service is temporarily unavailable. Please retry shortly."}), 502





@app.post("/api/route-nearby")
def api_route_nearby():
    """Find and order places within a corridor along the complete route."""
    import math

    body = request.get_json(silent=True) or {}
    coords = body.get("coordinates") or []

    if not isinstance(coords, list) or len(coords) < 2:
        return jsonify({"places": [], "error": "Route geometry is required."}), 400

    def haversine(a, b):
        lon1, lat1 = a
        lon2, lat2 = b
        radius = 6371.0
        p1, p2 = math.radians(lat1), math.radians(lat2)
        dp = math.radians(lat2 - lat1)
        dl = math.radians(lon2 - lon1)
        h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
        return 2 * radius * math.asin(math.sqrt(h))

    # Clean route coordinates and calculate cumulative route distance.
    route = []
    for pair in coords:
        try:
            point = (float(pair[0]), float(pair[1]))
            if -180 <= point[0] <= 180 and -90 <= point[1] <= 90:
                if not route or point != route[-1]:
                    route.append(point)
        except (TypeError, ValueError, IndexError):
            continue

    if len(route) < 2:
        return jsonify({"places": [], "error": "Valid route geometry is required."}), 400

    cumulative = [0.0]
    for i in range(1, len(route)):
        cumulative.append(cumulative[-1] + haversine(route[i - 1], route[i]))

    total_km = cumulative[-1]
    if total_km <= 0:
        return jsonify({"places": []})

    # Sample the whole route, not only its first few geometry points.
    interval_km = 3.0
    sample_count = min(48, max(2, math.ceil(total_km / interval_km) + 1))
    sample_distances = [total_km * i / (sample_count - 1) for i in range(sample_count)]

    def point_at_distance(distance):
        for i in range(1, len(cumulative)):
            if cumulative[i] >= distance:
                segment = cumulative[i] - cumulative[i - 1]
                ratio = 0 if segment == 0 else (distance - cumulative[i - 1]) / segment
                a, b = route[i - 1], route[i]
                return (
                    a[0] + (b[0] - a[0]) * ratio,
                    a[1] + (b[1] - a[1]) * ratio
                )
        return route[-1]

    samples = [point_at_distance(d) for d in sample_distances]
    # Wider spacing on exceptionally long routes needs a wider search radius.
    search_radius_m = max(2000, min(8000, (total_km / max(1, sample_count - 1)) * 750))
    max_distance_km = search_radius_m / 1000 + 0.75

    clauses = []
    for lon, lat in samples:
        around = f"around:{int(search_radius_m)},{lat:.6f},{lon:.6f}"
        clauses.extend([
            f'nwr({around})[amenity~"restaurant|cafe|fast_food"];',
            f'nwr({around})[amenity=fuel];',
            f'nwr({around})[tourism~"hotel|motel|guest_house|hostel"];',
            f'nwr({around})[amenity=parking];',
            f'nwr({around})[tourism~"attraction|museum|viewpoint|zoo|theme_park"];',
            f'nwr({around})[historic];'
        ])

    # Find the closest point on the route and its distance from the start.
    def route_position(point):
        best_distance = float("inf")
        best_along = 0.0

        for i in range(1, len(route)):
            a, b = route[i - 1], route[i]
            lat_mid = math.radians((a[1] + b[1]) / 2)
            x_scale = 111.32 * math.cos(lat_mid)
            y_scale = 110.574

            ax, ay = a[0] * x_scale, a[1] * y_scale
            bx, by = b[0] * x_scale, b[1] * y_scale
            px, py = point[0] * x_scale, point[1] * y_scale

            dx, dy = bx - ax, by - ay
            denom = dx * dx + dy * dy
            t = 0 if denom == 0 else max(0, min(1, ((px-ax)*dx + (py-ay)*dy) / denom))

            nearest = (ax + t * dx, ay + t * dy)
            distance = math.hypot(px - nearest[0], py - nearest[1])

            if distance < best_distance:
                best_distance = distance
                best_along = cumulative[i - 1] + t * (cumulative[i] - cumulative[i - 1])

        return best_distance, best_along

    try:
        # Send smaller batches to avoid Overpass 502 errors on long routes.
        endpoints = [
            "https://overpass-api.de/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter",
            "https://overpass.nchc.org.tw/api/interpreter"
        ]
        elements, errors = [], []

        for offset in range(0, len(clauses), 48):
            batch_query = '[out:json][timeout:35];(' + ''.join(clauses[offset:offset + 48]) + ');out center tags;'
            batch_ok = False

            for endpoint in endpoints:
                try:
                    response = requests.post(
                        endpoint,
                        data={"data": batch_query},
                        timeout=(10, 50),
                        headers={"User-Agent": "AITravelTourismStudentProject/1.0"}
                    )
                    response.raise_for_status()
                    elements.extend(response.json().get("elements", []))
                    batch_ok = True
                    break
                except requests.RequestException as batch_error:
                    errors.append(f"{endpoint}: {batch_error}")

            if not batch_ok:
                print("OVERPASS BATCH FAILED:", errors[-3:])
        
        if not elements:
            raise requests.RequestException("All Overpass requests failed or returned no data.")

        results, seen = [], set()

        for item in elements:
            tags = item.get("tags") or {}
            name = tags.get("name") or tags.get("brand")
            if not name:
                continue

            lat = item.get("lat") or (item.get("center") or {}).get("lat")
            lon = item.get("lon") or (item.get("center") or {}).get("lon")
            if lat is None or lon is None:
                continue

            point = (float(lon), float(lat))
            distance_km, along_km = route_position(point)

            # Exclude places that are not genuinely near the route corridor.
            if distance_km > max_distance_km:
                continue

            amenity = tags.get("amenity", "")
            tourism = tags.get("tourism", "")
            historic = tags.get("historic", "")

            if amenity == "fuel":
                kind = "Petrol bunk"
            elif amenity == "parking":
                kind = "Parking"
            elif amenity in ("restaurant", "cafe", "fast_food"):
                kind = "Restaurant"
            elif tourism in ("hotel", "motel", "guest_house", "hostel"):
                kind = "Hotel"
            elif tourism or historic:
                kind = "Tourist attraction"
            else:
                continue

            key = (str(name).casefold(), kind, round(float(lat), 5), round(float(lon), 5))
            if key in seen:
                continue
            seen.add(key)

            address_parts = [
                tags.get("addr:housenumber"), tags.get("addr:street"),
                tags.get("addr:suburb"), tags.get("addr:city"),
                tags.get("addr:state"), tags.get("addr:postcode")
            ]

            results.append({
                "name": name,
                "type": kind,
                "category": tourism or amenity or historic,
                "latitude": lat,
                "longitude": lon,
                "address": ", ".join(filter(None, address_parts)),
                "phone": tags.get("phone") or tags.get("contact:phone"),
                "website": tags.get("website") or tags.get("contact:website"),
                "image": tags.get("image"),
                "opening_hours": tags.get("opening_hours"),
                "description": tags.get("description") or tags.get("wikipedia"),
                "distance_from_route_km": round(distance_km, 2),
                "route_order_km": round(along_km, 2),
                "map_url": f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
            })

        results.sort(key=lambda place: place["route_order_km"])
        return jsonify({"places": results, "source": "OpenStreetMap", "route_distance_km": round(total_km, 1)})

    except requests.RequestException as error:
        print("ROUTE NEARBY SERVICE ERROR:", error)
        return jsonify({
            "places": [],
            "notice": "Nearby service data is temporarily unavailable."
        }), 502



# -----------------------------------------
# NEARBY HOTELS & RESTAURANTS (Geoapify)
# -----------------------------------------
from app.services.place_service import search_nearby


@app.get("/api/nearby")
def api_nearby():
    destination = (request.args.get("destination") or "").strip()
    if not destination:
        return jsonify({"error": "Destination is required."}), 400
    try:
        return jsonify(search_nearby(destination))
    except requests.RequestException as error:
        print("GEOAPIFY NEARBY SEARCH ERROR:", error)
        return jsonify({
            "hotels": [],
            "restaurants": [],
            "error": "Live hotel and restaurant listings are temporarily unavailable.",
            "notice": "Please retry in a moment or use the map search links.",
        }), 502
    except Exception as error:
        print("NEARBY SEARCH ERROR:", error)
        return jsonify({
            "hotels": [],
            "restaurants": [],
            "error": "Nearby listings could not be loaded.",
        }), 502


# -----------------------------------------
# START SERVER
# -----------------------------------------

if __name__ == "__main__":

    app.run(debug=True)