import unittest
from unittest.mock import patch
from urllib.error import URLError

from app import FORECAST_URL, GEOCODING_URL, app


class WeatherRouteTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch("app.fetch_json")
    def test_weather_by_coordinates_uses_selected_location(self, fetch):
        forecast = {"current": {"weather_code": 3}, "hourly": {}, "daily": {}}
        fetch.return_value = forecast
        response = self.client.get("/api/weather?latitude=25.39&longitude=68.37")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, forecast)
        self.assertEqual(fetch.call_args.args[1]["latitude"], 25.39)
        self.assertEqual(fetch.call_args.args[1]["longitude"], 68.37)

    @patch("app.fetch_json")
    def test_weather_by_coordinates_rejects_invalid_values(self, fetch):
        for query in ("", "latitude=nan&longitude=1", "latitude=91&longitude=1", "latitude=0&longitude=181"):
            with self.subTest(query=query):
                self.assertEqual(self.client.get(f"/api/weather?{query}").status_code, 400)
        fetch.assert_not_called()

    @patch("app.fetch_json", side_effect=URLError(TimeoutError()))
    def test_weather_by_coordinates_handles_timeout(self, fetch):
        self.assertEqual(self.client.get("/api/weather?latitude=0&longitude=0").status_code, 504)

    @patch("app.fetch_json")
    def test_search_returns_matching_locations(self, fetch):
        locations = [{"name": "London", "country": "United Kingdom"}]
        fetch.return_value = {"results": locations}

        response = self.client.get("/api/search", query_string={"name": " London "})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"results": locations})
        self.assertEqual(fetch.call_args.args[0], GEOCODING_URL)
        self.assertEqual(fetch.call_args.args[1]["name"], "London")

    @patch("app.fetch_json", return_value={})
    def test_search_empty_results(self, fetch):
        response = self.client.get("/api/search?name=unknown")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"results": []})

    @patch("app.fetch_json")
    def test_search_rejects_invalid_name(self, fetch):
        for name in ("", "a", "x" * 101):
            with self.subTest(name=name):
                self.assertEqual(self.client.get("/api/search", query_string={"name": name}).status_code, 400)
        fetch.assert_not_called()

    @patch("app.fetch_json", side_effect=URLError(TimeoutError()))
    def test_search_timeout(self, fetch):
        self.assertEqual(self.client.get("/api/search?name=London").status_code, 504)

    @patch("app.fetch_json", side_effect=URLError("connection failed"))
    def test_search_upstream_error(self, fetch):
        self.assertEqual(self.client.get("/api/search?name=London").status_code, 502)

    @patch("app.fetch_json")
    def test_weather_fetches_location_and_forecast(self, fetch):
        location = {"name": "London", "latitude": 51.5, "longitude": -0.12}
        forecast = {"current": {"temperature_2m": 12}, "hourly": {}, "daily": {}}
        fetch.side_effect = [{"results": [location]}, forecast]

        response = self.client.get("/weather", query_string={"city": " London "})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"location": location, "forecast": forecast})
        self.assertEqual(fetch.call_args_list[0].args[0], GEOCODING_URL)
        self.assertEqual(fetch.call_args_list[0].args[1]["name"], "London")
        self.assertEqual(fetch.call_args_list[1].args[0], FORECAST_URL)
        self.assertEqual(fetch.call_args_list[1].args[1]["latitude"], 51.5)
        self.assertEqual(fetch.call_args_list[1].args[1]["timezone"], "auto")

    @patch("app.fetch_json")
    def test_rejects_invalid_city_without_request(self, fetch):
        for city in ("", "a", "x" * 101):
            with self.subTest(city=city):
                self.assertEqual(self.client.get("/weather", query_string={"city": city}).status_code, 400)
        fetch.assert_not_called()

    @patch("app.fetch_json", return_value={})
    def test_city_not_found(self, fetch):
        self.assertEqual(self.client.get("/weather?city=unknown").status_code, 404)

    @patch("app.fetch_json", side_effect=URLError(TimeoutError()))
    def test_timeout(self, fetch):
        self.assertEqual(self.client.get("/weather?city=London").status_code, 504)

    @patch("app.fetch_json", side_effect=URLError("connection failed"))
    def test_upstream_error(self, fetch):
        self.assertEqual(self.client.get("/weather?city=London").status_code, 502)

    @patch("app.fetch_json", return_value={"results": [{}]})
    def test_invalid_location_response(self, fetch):
        self.assertEqual(self.client.get("/weather?city=London").status_code, 502)


if __name__ == "__main__":
    unittest.main()