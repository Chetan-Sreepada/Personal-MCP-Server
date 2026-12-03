import httpx

GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
FIELDS = "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code"


async def fetch_weather(city: str) -> dict | None:
    """Return current weather, or None if the city is not found."""
    async with httpx.AsyncClient(timeout=10) as client:
        response = await client.get(GEO_URL, params={"name": city, "count": 1})
        response.raise_for_status()
        results = response.json().get("results")
        if not results:
            return None
        place = results[0]

        response = await client.get(
            WEATHER_URL,
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": FIELDS,
                "timezone": "auto",
            },
        )
        response.raise_for_status()
        data = response.json()

    return {
        "city": place["name"],
        "region": place.get("admin1", ""),
        "country": place.get("country", ""),
        "current": data["current"],
        "units": data["current_units"],
        "source": "Open-Meteo.com",
    }