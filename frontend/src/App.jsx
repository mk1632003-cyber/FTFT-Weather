import React, { useState } from "react";
import axios from "axios";

export default function App() {
  const [city, setCity] = useState("");
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchWeather = async (e) => {
    e.preventDefault();
    if (!city.trim()) return;
    setLoading(true);
    setError("");
    setWeather(null);
    try {
      const resp = await axios.get("/api/weather", {
        params: { city },
      });
      setWeather(resp.data);
    } catch (err) {
      if (err.response && err.response.data?.detail) {
        setError(err.response.data.detail);
      } else {
        setError("Network error – please try again.");
      }
    } finally {
      setLoading(false);
    }
  };

  const condition = weather?.condition?.toLowerCase() || "";
  const weatherTheme = weather
    ? condition.includes("rain") || condition.includes("storm")
      ? "rainy"
      : condition.includes("cloud") || condition.includes("overcast")
      ? "cloudy"
      : condition.includes("sun") || condition.includes("clear")
      ? "sunny"
      : "default"
    : "default";

  const isSunny = weatherTheme === "sunny";
  const isCloudy = weatherTheme === "cloudy";
  const isRainy = weatherTheme === "rainy";

  const now = new Date();
  const currentDay = now.toLocaleDateString(undefined, { weekday: "long" });
  const currentDate = now.toLocaleDateString(undefined, {
    month: "long",
    day: "numeric",
    year: "numeric",
  });

  return (
    <div className={`relative min-h-screen overflow-hidden text-gray-100 weather-${weatherTheme}`}>
      <div className="absolute inset-0 sky-gradient" />
      <div className="pointer-events-none absolute inset-0">
        {isSunny && <div className="sun" />}
        <div className="cloud cloud-1" />
        <div className="cloud cloud-2" />
        <div className="cloud cloud-3" />
        <div className="rain rain-1">
          <span />
          <span />
          <span />
          <span />
          <span />
        </div>
        <div className="rain rain-2">
          <span />
          <span />
          <span />
          <span />
          <span />
        </div>
      </div>

      <div className="relative z-10 flex min-h-screen flex-col items-center justify-center px-4 py-10">
        <div className="mb-10 text-center">
          <p className="text-sm uppercase tracking-[0.4em] text-sky-300/70">FTFT WEATHER</p>
          <h1 className="mt-4 text-4xl font-semibold tracking-tight text-white sm:text-5xl">
            Elevate your forecast check
          </h1>
          <p className="mt-3 max-w-2xl text-sm text-slate-300 sm:text-base">
            Enter any city to fetch live weather.
          </p>
        </div>

        <form
          onSubmit={fetchWeather}
          className="mb-8 flex w-full max-w-xl flex-col gap-4 rounded-3xl border border-white/10 bg-white/5 p-5 shadow-[0_24px_80px_rgba(15,23,42,0.55)] backdrop-blur-xl"
        >
          <div className="flex flex-col gap-4 sm:flex-row">
            <input
              type="text"
              placeholder="Enter city name"
              value={city}
              onChange={(e) => setCity(e.target.value)}
              className="flex-1 rounded-2xl border border-slate-700 bg-slate-900/90 px-4 py-3 text-white outline-none transition focus:border-sky-400 focus:ring-2 focus:ring-sky-400/30"
            />
            <button
              type="submit"
              className="inline-flex items-center justify-center rounded-2xl bg-sky-500 px-6 py-3 text-sm font-semibold text-white transition hover:bg-sky-400"
            >
              Search
            </button>
          </div>
        </form>

        {loading && (
          <div className="mb-6 rounded-2xl bg-slate-900/90 px-5 py-3 text-sky-200 shadow-lg shadow-slate-950/40">
            Loading weather…
          </div>
        )}

        {error && (
          <div className="mb-6 rounded-2xl bg-rose-800/90 px-5 py-3 text-red-100 shadow-lg shadow-rose-950/40">
            {error}
          </div>
        )}

        {weather && (
          <div className="w-full max-w-xl rounded-[2rem] border border-white/10 bg-slate-900/90 p-8 shadow-[0_30px_90px_rgba(15,23,42,0.55)]">
            <div className="mb-6 flex items-center justify-between gap-4">
              <div>
                <p className="text-sm uppercase tracking-[0.35em] text-sky-300/70">Current in</p>
                <h2 className="mt-2 text-4xl font-semibold text-white">{weather.city}</h2>
              </div>
              <div className="rounded-3xl bg-slate-800/80 px-4 py-3 text-right text-slate-200 shadow-inner shadow-slate-950/20">
                <p className="text-xs uppercase tracking-[0.35em] text-slate-400">Condition</p>
                <p className="mt-2 text-xl font-semibold text-sky-300">{weather.condition}</p>
              </div>
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div className="rounded-3xl bg-slate-950/80 p-5">
                <p className="text-sm text-slate-400">Temperature</p>
                <p className="mt-3 text-3xl font-semibold text-white">{weather.temperature}°C</p>
              </div>
              <div className="rounded-3xl bg-slate-950/80 p-5">
                <p className="text-sm text-slate-400">Humidity</p>
                <p className="mt-3 text-3xl font-semibold text-white">{weather.humidity}%</p>
              </div>
              <div className="rounded-3xl bg-slate-950/80 p-5">
                <p className="text-sm text-slate-400">Wind Speed</p>
                <p className="mt-3 text-3xl font-semibold text-white">{weather.wind_speed} m/s</p>
              </div>
              <div className="rounded-3xl bg-slate-950/80 p-5">
                <p className="text-sm text-slate-400">{currentDay}</p>
                <p className="mt-3 text-3xl font-semibold text-white">{currentDate}</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
