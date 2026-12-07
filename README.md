# Weather Dashboard

A lightweight Flask weather dashboard. Search for a city or postal code to see its current temperature, conditions, feels-like temperature, humidity, and wind. When a search matches multiple places, choose the intended location from the results.

Weather and location information is fetched from the Open-Meteo Geocoding and Forecast APIs. The app does not require an API key, but it does require an internet connection.

## Requirements

- Python 3.9 or later
- pip

## Run locally

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser. The development server listens on localhost.

## Tests

With the dependencies installed, run:

```bash
python -m unittest discover -s tests -v
```

The tests use Flask's test client and mock external API requests.

## API routes

- `GET /` serves the dashboard.
- `GET /weather?city=<name>` returns the first matching location and its forecast.
- `GET /api/search?name=<name>` returns matching locations.
- `GET /api/weather?latitude=<lat>&longitude=<lon>` returns a forecast for the supplied coordinates.

Invalid input returns HTTP 400. Upstream service errors and timeouts are reported as HTTP 502 and 504, respectively.

## Data attribution and usage

The dashboard attributes location data to [Open-Meteo](https://open-meteo.com/) and [GeoNames](https://www.geonames.org/). Review Open-Meteo's [terms](https://open-meteo.com/en/terms) and applicable usage limits before using or deploying the app, especially for commercial use.
