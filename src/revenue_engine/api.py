from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from pathlib import Path

from revenue_engine.forecasting import build_forecast, load_occupancy_model
from revenue_engine.schemas import ForecastRequest, ForecastResponse

app = FastAPI(title="Hotel Revenue Intelligence API", version="0.1.0")

FRONTEND_PATH = Path("frontend")
MODEL = load_occupancy_model()

if FRONTEND_PATH.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_PATH / "assets"), name="assets")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def dashboard():
    return FileResponse(FRONTEND_PATH / "index.html")


@app.post("/forecast", response_model=ForecastResponse)
def forecast(request: ForecastRequest) -> ForecastResponse:
    response, _ = build_forecast(request, model=MODEL)
    return response
