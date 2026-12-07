import json
import math
import socket
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from flask import Flask, jsonify, render_template, request


app = Flask(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_json(url, params):
    with urlopen(f"{url}?{urlencode(params)}", timeout=10) as response:
        data = json.load(response)
    if not isinstance(data, dict):
        raise ValueError("Invalid upstream response")
    return data


def fetch_forecast(latitude, longitude):
    forecast = fetch_json(
        FORECAST_URL,
        {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,precipitation,wind_speed_10m,weather_code,is_day",
            "hourly": "temperature_2m,precipitation_probability,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code",
            "forecast_days": 7,
            "timezone": "auto",
            "timeformat": "unixtime",
        },
    )
    if forecast.get("error") or not all(key in forecast for key in ("current", "hourly", "daily")):
        raise ValueError("Invalid forecast")
    return forecast


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/search")
def search():
    name = request.args.get("name", "").strip()
    if not 2 <= len(name) <= 100:
        return jsonify(error="Search must be between 2 and 100 characters."), 400

    try:
        data = fetch_json(
            GEOCODING_URL,
            {"name": name, "count": 10, "language": "en", "format": "json"},
        )
        locations = data.get("results", [])
        if data.get("error") or not isinstance(locations, list):
            raise ValueError("Invalid location results")
    except (TimeoutError, socket.timeout):
        return jsonify(error="Location service timed out."), 504
    except URLError as error:
        if isinstance(error.reason, (TimeoutError, socket.timeout)):
            return jsonify(error="Location service timed out."), 504
        return jsonify(error="Location service is unavailable."), 502
    except (ValueError, TypeError, OSError):
        return jsonify(error="Location service returned an invalid response."), 502

    return jsonify(results=locations)


@app.get("/api/weather")
def weather_by_coordinates():
    try:
        latitude = float(request.args.get("latitude", ""))
        longitude = float(request.args.get("longitude", ""))
        if not (math.isfinite(latitude) and -90 <= latitude <= 90 and
                math.isfinite(longitude) and -180 <= longitude <= 180):
            raise ValueError("Invalid coordinates")
    except ValueError:
        return jsonify(error="Valid latitude and longitude are required."), 400

    try:
        forecast = fetch_forecast(latitude, longitude)
    except (TimeoutError, socket.timeout):
        return jsonify(error="Weather service timed out."), 504
    except URLError as error:
        if isinstance(error.reason, (TimeoutError, socket.timeout)):
            return jsonify(error="Weather service timed out."), 504
        return jsonify(error="Weather service is unavailable."), 502
    except (ValueError, KeyError, TypeError, OSError):
        return jsonify(error="Weather service returned an invalid response."), 502
    return jsonify(forecast)


@app.get("/weather")
def weather():
    city = request.args.get("city", "").strip()
    if not 2 <= len(city) <= 100:
        return jsonify(error="City must be between 2 and 100 characters."), 400

    try:
        geocoding = fetch_json(
            GEOCODING_URL,
            {"name": city, "count": 1, "language": "en", "format": "json"},
        )
        locations = geocoding.get("results", [])
        if not isinstance(locations, list):
            raise ValueError("Invalid location results")
        if not locations:
            return jsonify(error="City not found."), 404

        location = locations[0]
        forecast = fetch_forecast(location["latitude"], location["longitude"])
    except (TimeoutError, socket.timeout):
        return jsonify(error="Weather service timed out."), 504
    except URLError as error:
        if isinstance(error.reason, (TimeoutError, socket.timeout)):
            return jsonify(error="Weather service timed out."), 504
        return jsonify(error="Weather service is unavailable."), 502
    except (ValueError, KeyError, TypeError, OSError):
        return jsonify(error="Weather service returned an invalid response."), 502

    return jsonify(location=location, forecast=forecast)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)