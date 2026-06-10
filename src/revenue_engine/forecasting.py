from pathlib import Path

from revenue_engine.config import DEFAULT_PRICING_CONFIG
from revenue_engine.features import build_feature_row
from revenue_engine.model import load_model
from revenue_engine.pricing import PriceRecommendation, recommend_rate
from revenue_engine.schemas import ForecastRequest, ForecastResponse


MODEL_PATH = Path("models/occupancy_model.joblib")


def load_occupancy_model():
    return load_model(MODEL_PATH) if MODEL_PATH.exists() else None


def estimate_occupancy(request: ForecastRequest, model=None) -> float:
    features = build_feature_row(
        hotel_id=request.hotel_id,
        room_type=request.room_type,
        stay_date=request.stay_date,
        current_bookings=request.current_bookings,
        room_capacity=request.room_capacity,
        days_until_arrival=request.days_until_arrival,
        base_rate=request.base_rate,
        competitor_rate=request.competitor_rate,
        event_score=request.event_score,
    )

    if model is not None:
        prediction = float(model.predict(features)[0])
        return round(max(0.0, min(0.99, prediction)), 4)

    current_occupancy = float(features["current_occupancy"].iloc[0])
    lead_time_boost = max(0.0, min(0.18, request.days_until_arrival / 365))
    event_boost = request.event_score * 0.12
    return round(min(0.99, current_occupancy + lead_time_boost + event_boost), 4)


def build_forecast(request: ForecastRequest, model=None) -> tuple[ForecastResponse, PriceRecommendation]:
    predicted_occupancy = estimate_occupancy(request, model=model)
    current_occupancy = request.current_bookings / request.room_capacity
    recommendation = recommend_rate(
        base_rate=request.base_rate,
        predicted_occupancy=predicted_occupancy,
        current_occupancy=current_occupancy,
        competitor_rate=request.competitor_rate,
        config=DEFAULT_PRICING_CONFIG,
    )

    return (
        ForecastResponse(
            hotel_id=request.hotel_id,
            room_type=request.room_type,
            stay_date=request.stay_date,
            predicted_occupancy=predicted_occupancy,
            recommended_rate=recommendation.rate,
            pricing_reason=recommendation.reason,
        ),
        recommendation,
    )

