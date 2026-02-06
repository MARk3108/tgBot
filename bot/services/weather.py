import requests
from ..config import OPENWEATHER_API_KEY

def get_temperature(city: str) -> float | None:
    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric",
            },
            timeout=10,
        )
        response.raise_for_status()
        return float(response.json()["main"]["temp"])
    except requests.RequestException:
        return None
    except (KeyError, ValueError, TypeError):
        return None

