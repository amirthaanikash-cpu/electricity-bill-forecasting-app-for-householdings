import requests


class WeatherService:
    """
    Thin wrapper around the OpenWeatherMap API. If no API key is
    configured (Config.WEATHER_API_KEY empty), falls back to a clearly
    labeled simulated reading so the rest of the app keeps working
    end-to-end during development.
    """

    def __init__(self, api_key: str, base_url: str):
        self.api_key = api_key
        self.base_url = base_url

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def get_current_weather(self, lat: float, lon: float) -> dict:
        if not self.is_configured():
            return self._simulated_weather()

        try:
            response = requests.get(
                f"{self.base_url}/weather",
                params={
                    "lat": lat,
                    "lon": lon,
                    "appid": self.api_key,
                    "units": "metric",
                },
                timeout=6,
            )
            response.raise_for_status()
            data = response.json()

            return {
                "temperature_c": round(data["main"]["temp"], 1),
                "humidity_percentage": data["main"]["humidity"],
                "wind_speed_kmh": round(data["wind"]["speed"] * 3.6, 1),
                "condition": self._map_condition(data["weather"][0]["main"]),
                "simulated": False,
            }
        except (requests.RequestException, KeyError, IndexError):
            return self._simulated_weather()

    def get_weather_forecast(self, lat: float, lon: float, days: int = 7) -> list:
        if not self.is_configured():
            return [self._simulated_weather(day_offset=i) for i in range(days)]

        try:
            response = requests.get(
                f"{self.base_url}/forecast",
                params={
                    "lat": lat,
                    "lon": lon,
                    "appid": self.api_key,
                    "units": "metric",
                    "cnt": days * 8,  # 3-hour steps
                },
                timeout=6,
            )
            response.raise_for_status()
            data = response.json()

            daily = []
            seen_dates = set()
            for entry in data.get("list", []):
                date = entry["dt_txt"].split(" ")[0]
                if date in seen_dates:
                    continue
                seen_dates.add(date)
                daily.append({
                    "date": date,
                    "temperature_c": round(entry["main"]["temp"], 1),
                    "humidity_percentage": entry["main"]["humidity"],
                    "wind_speed_kmh": round(entry["wind"]["speed"] * 3.6, 1),
                    "condition": self._map_condition(entry["weather"][0]["main"]),
                    "simulated": False,
                })
                if len(daily) >= days:
                    break
            return daily
        except (requests.RequestException, KeyError, IndexError):
            return [self._simulated_weather(day_offset=i) for i in range(days)]

    @staticmethod
    def _map_condition(owm_main: str) -> str:
        """Maps OpenWeatherMap's condition vocabulary to the model's trained categories."""
        mapping = {
            "Clear": "Clear",
            "Clouds": "Cloudy",
            "Rain": "Rainy",
            "Drizzle": "Rainy",
            "Thunderstorm": "Stormy",
            "Fog": "Foggy",
            "Mist": "Foggy",
            "Haze": "Foggy",
        }
        return mapping.get(owm_main, "Pleasant")

    @staticmethod
    def _simulated_weather(day_offset: int = 0) -> dict:
        """Deterministic simulated fallback so the UI never breaks without an API key."""
        import hashlib
        seed = int(hashlib.md5(str(day_offset).encode()).hexdigest(), 16)

        return {
            "temperature_c": round(24 + (seed % 12), 1),
            "humidity_percentage": 40 + (seed % 40),
            "wind_speed_kmh": round(5 + (seed % 20), 1),
            "condition": ["Clear", "Sunny", "Cloudy", "Pleasant", "Rainy"][seed % 5],
            "simulated": True,
        }
