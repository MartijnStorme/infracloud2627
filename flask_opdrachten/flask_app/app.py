from datetime import datetime
from flask import Flask, jsonify, render_template_string, request
import requests

app = Flask(__name__)

WEATHER_CODES = {
    0: "Heldere hemel",
    1: "Overwegend helder",
    2: "Gedeeltelijk bewolkt",
    3: "Bewolkt",
    45: "Mist",
    48: "Aanvriezende mist",
    51: "Lichte motregen",
    53: "Matige motregen",
    55: "Dichte motregen",
    61: "Lichte regen",
    63: "Matige regen",
    65: "Zware regen",
    71: "Lichte sneeuwval",
    73: "Matige sneeuwval",
    75: "Zware sneeuwval",
    80: "Lichte buien",
    81: "Matige buien",
    82: "Zware buien",
    95: "Onweer",
}

def wind_direction_text(deg):
    if deg is None:
        return "n.v.t."
    dirs = ["N", "NO", "O", "ZO", "Z", "ZW", "W", "NW"]
    return dirs[int((deg + 22.5) // 45) % 8]

def detect_location_by_ip():
    try:
        r = requests.get("http://ip-api.com/json/", timeout=5).json()
        if r.get("status") == "success":
            return r.get("city", "Onbekend"), r.get("country", ""), r["lat"], r["lon"], "IP-locatie"
    except Exception:
        pass
    return "Brussels", "België", 50.85045, 4.34878, "Standaard fallback"

def reverse_geocode(lat, lon):
    try:
        r = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"lat": lat, "lon": lon, "format": "json"},
            headers={"User-Agent": "LABVM-WeatherApp/1.0"},
            timeout=5,
        ).json()
        addr = r.get("address", {})
        city = addr.get("city") or addr.get("town") or addr.get("village") or addr.get("municipality") or "Huidige locatie"
        country = addr.get("country", "")
        return city, country
    except Exception:
        return "Huidige locatie", ""

def get_weather_data(city=None, lat=None, lon=None):
    if lat is not None and lon is not None:
        city_name, country = reverse_geocode(lat, lon)
        source = "Browser GPS/Wi-Fi"
    elif city:
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": city, "count": 1, "language": "nl"},
            timeout=10,
        ).json()
        if not geo.get("results"):
            return None, f"Locatie '{city}' niet gevonden"
        place = geo["results"][0]
        city_name, country = place["name"], place.get("country", "")
        lat, lon = place["latitude"], place["longitude"]
        source = "Opgegeven stad"
    else:
        city_name, country, lat, lon, source = detect_location_by_ip()

    w = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "current_weather": True},
        timeout=10,
    ).json()
    cw = w.get("current_weather", {})
    code = cw.get("weathercode")
    winddir = cw.get("winddirection")

    return {
        "city": city_name,
        "country": country,
        "latitude": round(float(lat), 5),
        "longitude": round(float(lon), 5),
        "location_source": source,
        "current_datetime": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "temperature": cw.get("temperature"),
        "windspeed": cw.get("windspeed"),
        "winddirection": winddir,
        "wind_compass": wind_direction_text(winddir),
        "weathercode": code,
        "weather_description": WEATHER_CODES.get(code, f"Code {code}"),
        "measurement_time": cw.get("time"),
    }, None

MAP_HTML = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Weer & Kaart — {{ d.city }}</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <style>
    body { font-family: Arial, sans-serif; margin: 16px; }
    .info { margin-bottom: 12px; line-height: 1.6; }
    button { padding: 6px 12px; margin-bottom: 10px; cursor: pointer; }
    #map { height: 420px; width: 100%; }
  </style>
</head>
<body>
  <h3>Kaart & Weerbericht — {{ d.city }}{% if d.country %} ({{ d.country }}){% endif %}</h3>
  <button onclick="useBrowserLocation()">Gebruik mijn exacte browserlocatie</button>
  <div class="info">
    <strong>Locatiebron:</strong> {{ d.location_source }} ({{ d.latitude }}, {{ d.longitude }})<br>
    <strong>Huidige datum en tijd:</strong> {{ d.current_datetime }}<br>
    <strong>Weer:</strong> {{ d.weather_description }}<br>
    <strong>Temperatuur:</strong> {{ d.temperature }} °C<br>
    <strong>Windsnelheid:</strong> {{ d.windspeed }} km/u ({{ d.wind_compass }}, {{ d.winddirection }}°)<br>
    <strong>Metingstijd API:</strong> {{ d.measurement_time }}
  </div>
  <div id="map"></div>
  <script>
    const map = L.map('map').setView([{{ d.latitude }}, {{ d.longitude }}], 12);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap'
    }).addTo(map);
    L.marker([{{ d.latitude }}, {{ d.longitude }}]).addTo(map)
      .bindPopup("<b>{{ d.city }}</b><br>{{ d.weather_description }}, {{ d.temperature }} °C<br>Wind: {{ d.windspeed }} km/u")
      .openPopup();

    function useBrowserLocation() {
      if (!navigator.geolocation) {
        alert("Geolocatie wordt niet ondersteund door deze browser.");
        return;
      }
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          const lat = pos.coords.latitude;
          const lon = pos.coords.longitude;
          window.location.href = `/map?lat=${lat}&lon=${lon}`;
        },
        (err) => {
          alert("Locatie niet kunnen ophalen: " + err.message);
        }
      );
    }

    // Automatisch browserlocatie opvragen als er nog geen lat/lon of city in de URL staat
    const params = new URLSearchParams(window.location.search);
    if (!params.has("lat") && !params.has("city") && navigator.geolocation) {
      navigator.geolocation.getCurrentPosition((pos) => {
        window.location.replace(`/map?lat=${pos.coords.latitude}&lon=${pos.coords.longitude}`);
      });
    }
  </script>
</body>
</html>
"""

@app.route("/")
@app.route("/map")
def map_view():
    city = request.args.get("city")
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    data, err = get_weather_data(city=city, lat=lat, lon=lon)
    if err:
        return f"<h3>{err}</h3>", 404
    return render_template_string(MAP_HTML, d=data)

@app.route("/weather")
def weather():
    city = request.args.get("city")
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)
    data, err = get_weather_data(city=city, lat=lat, lon=lon)
    if err:
        return jsonify({"error": err}), 404
    return jsonify(data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
