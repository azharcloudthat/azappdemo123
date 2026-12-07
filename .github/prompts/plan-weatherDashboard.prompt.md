## Plan: Weather Dashboard

Build a responsive weather dashboard using Flask, vanilla HTML, CSS and JavaScript. Flask serves the interface and retrieves live data from Open-Meteo's geocoding and forecast APIs.

### Scope

- Display London by default, using matching coordinates and a clearly visible location label.
- Support city search, current conditions, the next 24 hours and a seven-day outlook.
- Use Celsius, km/h and the selected location's local time.
- Exclude location detection, saved cities, unit switching, accounts, databases and deployment from the first version.
- Open-Meteo's free API requires no key for eligible non-commercial use and is subject to its terms and usage limits.

### Architecture

```mermaid
flowchart LR
	User --> Browser["Browser: HTML, CSS and JavaScript"]
	Browser -->|Page and API requests| Flask["Flask application"]
	Flask -->|City search| Geo["Open-Meteo Geocoding API"]
	Flask -->|Forecast| Weather["Open-Meteo Forecast API"]
```

The Flask application runs locally for the first version. A future Azure App Service deployment can host the same application, with infrastructure defined using Bicep or Terraform. The infrastructure choice and deployment are deferred.

### Data Flow

```mermaid
sequenceDiagram
	actor User
	participant UI as Browser
	participant App as Flask
	participant Geo as Open-Meteo Geocoding
	participant Weather as Open-Meteo Forecast

	User->>UI: Open dashboard
	UI->>App: Request London forecast
	App->>Weather: Forecast for London coordinates
	Weather-->>App: Current, hourly and daily data
	App-->>UI: Forecast JSON
	UI-->>User: Display weather

	User->>UI: Search for a city
	UI->>App: Search by name
	App->>Geo: Geocoding request
	Geo-->>App: Matching locations
	App-->>UI: Search results
	User->>UI: Select a location
	UI->>App: Request forecast by coordinates
	App->>Weather: Forecast request
	Weather-->>App: Forecast data
	App-->>UI: Forecast JSON
	UI-->>User: Display local weather and time
```

### Future Azure Readiness

- Keep dependencies in `requirements.txt` and deployment-specific configuration in environment variables.
- Use a production WSGI server on Azure rather than Flask's development server, and do not rely on local files for persistent data.
- Review Open-Meteo's terms and usage limits before public deployment.
- Choose Bicep or Terraform and create infrastructure templates when deployment is in scope; do not provision Azure resources as part of this plan.

### Project Structure

- `app.py`: Flask routes, input validation and Open-Meteo requests.
- `templates/index.html`: semantic dashboard markup.
- `static/style.css`: responsive layout and visual styling.
- `static/app.js`: search, request handling and rendering.
- `tests/test_app.py`: backend tests using Flask's test client and mocked upstream requests.
- `requirements.txt`: Flask dependency.
- `README.md`: Windows setup, usage, attribution and API limitations.

### Backend

1. Create the Flask app and serve the dashboard at `/`. Use Python's standard-library HTTP client with an explicit timeout; bind the development server to localhost.
2. Add `GET /api/search?name=...`. Trim and validate the search term, require 2 to 100 characters, and call Open-Meteo's geocoding endpoint. Return a `results` array, including an empty array when there are no matches. Preserve names, coordinates, region and country for disambiguation.
3. Add `GET /api/weather?latitude=...&longitude=...`. Require finite numeric coordinates in the ranges -90 to 90 and -180 to 180. Call only the fixed Open-Meteo forecast endpoint; do not accept arbitrary upstream URLs.
4. Request these forecast fields with `forecast_days=7`, `timezone=auto` and `timeformat=unixtime`:
	- Current: temperature, apparent temperature, humidity, precipitation, wind speed, weather code and day/night indicator.
	- Hourly: temperature, precipitation probability and weather code.
	- Daily: maximum and minimum temperatures and weather code.
5. Return consistent JSON errors with a human-readable `error`: HTTP 400 for invalid input, 502 for upstream failures or invalid responses, and 504 for timeouts. Avoid exposing internal error details.

### Frontend

1. Build an accessible search control and results list that displays the city, region and country. Support keyboard and touch selection, debounce requests, and show no-results and search-error states.
2. Show current temperature and conditions, feels-like temperature, humidity, wind and precipitation. Map Open-Meteo's WMO weather codes to readable descriptions and appropriate icons; provide a fallback for unknown codes and missing values.
3. Display the next 24 hourly forecasts and seven daily high/low forecasts. Format timestamps using the returned timezone and handle daily dates according to Open-Meteo's Unix-time semantics, including daylight-saving transitions.
4. Prevent stale search or forecast responses from replacing newer selections. Render user and API text safely, without inserting untrusted HTML.
5. Provide clear loading, empty and error states with a retry path. Keep the interface usable on mobile and desktop, with visible focus states, suitable contrast and no overlapping content.
6. Include visible Open-Meteo weather attribution and GeoNames location-data attribution.

### Tests And Verification

1. Add backend tests for successful search and forecast requests, no matches, invalid or non-finite coordinates, invalid search terms, malformed upstream JSON, HTTP failures and timeouts. Mock all external requests and assert the outgoing forecast parameters.
2. Run `python -m unittest discover -s tests -v` after installing the dependencies.
3. Start the app on an available localhost port. Verify live searches, same-name cities, current conditions, 24 hourly entries, seven daily entries, location-specific times, daylight-saving boundaries and upstream error handling.
4. Check keyboard navigation, loading and retry states, and mobile and desktop layouts for overflow or overlap. Report the local URL and any checks that could not be completed.
5. Document virtual-environment setup, dependency installation, startup, test commands, attribution and Open-Meteo usage restrictions in the README.