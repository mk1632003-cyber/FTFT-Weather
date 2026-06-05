# FTFT WEATHER

FTFT WEATHER is a full-stack weather web application that delivers live city-based weather forecasts with a polished UI and unified deployment workflow.

## Features

- Full-stack app with React + Vite + Tailwind frontend and Python FastAPI backend
- Live city search with Open-Meteo geocoding and current weather data
- Displays temperature, humidity, wind speed, weather condition, and current date
- Clean, dark-themed search UI with responsive layout
- One-command startup from repository root: `npm run dev`
- Backend serves both API and built frontend assets
- Port conflict handling for local development
- Backend data normalization and nearest-hour humidity lookup

## Tech Stack

- Frontend: React, Vite, Tailwind CSS
- Backend: Python, FastAPI, httpx
- Weather provider: Open-Meteo
- Deployment helper: Node/npm launcher script

## Getting Started

### Prerequisites

- Python 3.13+
- Node.js and npm
- Git (for repo cloning)

### Install

```powershell
cd /d d:\Weather\backend
C:/Users/mk163/AppData/Local/Programs/Python/Python313/python.exe -m pip install -r requirements.txt
cd /d d:\Weather\frontend
npm install
```

### Run the app

From the repository root:

```powershell
cd /d d:\Weather
npm run dev
```

The app will build the frontend, start the backend, and print the URL to open in your browser.

## Project Structure

- `backend/` — FastAPI server, API endpoints, static file serving
- `frontend/` — React app, UI, weather display
- `run.py` — unified launcher script for build and backend startup
- `package.json` — root script to run the full app from `npm run dev`

## Resume/Portfolio Summary

Full-stack developer who built `FTFT WEATHER`, a polished weather web application with a React/Vite/Tailwind frontend and Python FastAPI backend. Implemented Open-Meteo integration for city geocoding and live weather retrieval, normalized API responses, and created a single-command launch workflow. Delivered a clean user interface for temperature, humidity, wind speed, and weather condition display.

---

Add this repository to GitHub with the README above so viewers instantly understand the project, tech stack, and how to run it.