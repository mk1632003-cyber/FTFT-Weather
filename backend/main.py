import os
import logging
from datetime import datetime
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, validator

logging.basicConfig(level=logging.INFO)
app = FastAPI(
    title="SkyLine Weather Proxy",
    description="Fetches and normalises live weather data from Open-Meteo."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:5174",
        "http://localhost:5174",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIST = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend", "dist"))
app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")
app.mount("/assets/", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets_slash")

# ----------- Pydantic models ----------- #
class WeatherResponse(BaseModel):
    city: str = Field(..., description="Name of the city")
    country: str = Field(..., description="Country code")
    state: str | None = Field(None, description="State or region if available")
    temperature: float = Field(..., description="Current temperature in Celsius")
    humidity: int = Field(..., description="Relative humidity in percent")
    wind_speed: float = Field(..., description="Wind speed in m/s")
    condition: str = Field(..., description="Weather condition description (e.g., Sunny)")
    source: str = Field(..., description="Weather data source provider")

    @validator("city")
    def strip_city(cls, v: str) -> str:
        return v.strip()

# ----------- Helper ----------- #
async def fetch_geocode(city: str) -> dict:
    """Resolve the city name to latitude and longitude using Open-Meteo."""
    url = "https://geocoding-api.open-meteo.com/v1/search"
    params = {
        "name": city,
        "count": 1,
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()
        locations = data.get("results") or []
        if not locations:
            raise HTTPException(
                status_code=404,
                detail="Location query invalid. City not found."
            )
        return locations[0]

async def fetch_weather(city: str) -> dict:
    """Fetch current weather from Open-Meteo for the resolved location."""
    location = await fetch_geocode(city)
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "current_weather": True,
        "hourly": "relativehumidity_2m",
        "timezone": location.get("timezone", "auto"),
    }
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        raw = resp.json()
        raw["resolved_location"] = location
        return raw

def weathercode_to_description(code: int) -> str:
    if code == 0:
        return "Clear"
    if code in (1, 2):
        return "Partly Cloudy"
    if code == 3:
        return "Overcast"
    if code in (45, 48):
        return "Fog"
    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "Rainy"
    if code in (71, 73, 75, 77, 85, 86):
        return "Snowy"
    if code in (95, 96, 99):
        return "Thunderstorm"
    return "Unknown"


def get_nearest_humidity(current_time: str, times: list[str], humidity_values: list[int]) -> int:
    try:
        current_dt = datetime.fromisoformat(current_time)
    except (ValueError, TypeError):
        return 0

    nearest_humidity = None
    nearest_delta = None
    for time_str, humidity_value in zip(times, humidity_values):
        try:
            dt = datetime.fromisoformat(time_str)
        except ValueError:
            continue

        delta = abs((dt - current_dt).total_seconds())
        if nearest_delta is None or delta < nearest_delta:
            nearest_delta = delta
            nearest_humidity = humidity_value

    return int(nearest_humidity) if nearest_humidity is not None else 0


def normalise(raw: dict) -> WeatherResponse:
    """Pick the fields we want and map them to our schema."""
    location = raw.get("resolved_location", {})
    current = raw.get("current_weather", {})
    humidity = 0
    hourly = raw.get("hourly", {})
    if current and hourly:
        times = hourly.get("time", [])
        humidity_values = hourly.get("relativehumidity_2m", [])
        humidity = get_nearest_humidity(current.get("time"), times, humidity_values)
    return WeatherResponse(
        city=location.get("name", ""),
        country=location.get("country_code", ""),
        state=location.get("admin1"),
        temperature=current.get("temperature", 0.0),
        humidity=humidity,
        wind_speed=current.get("windspeed", 0.0),
        condition=weathercode_to_description(current.get("weathercode", -1)),
        source="Open-Meteo",
    )

# ----------- Endpoint ----------- #
@app.get("/api/weather", response_model=WeatherResponse, responses={
    404: {"description": "City not found"},
    503: {"description": "Service unavailable"},
})
async def get_weather(
    city: str = Query(..., min_length=1, description="Name of the city")
):
    """Fetches live weather and returns a tidy JSON payload."""
    try:
        logging.info(f"Fetching weather for city: {city}")
        raw = await fetch_weather(city)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail="Location query invalid. City not found."
            )
        else:
            raise HTTPException(
                status_code=503,
                detail="Unable to reach weather service. Please try again later."
            )
    except httpx.RequestError as e:
        logging.error(f"Network error while contacting the weather provider: {e}")
        raise HTTPException(
            status_code=503,
            detail="Weather service unavailable (network issue)."
        )

    return normalise(raw)

# Health check endpoint (optional)
@app.get("/health")
async def health():
    return JSONResponse({"status": "ok"})

@app.get("/")
async def spa_index():
    return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))
