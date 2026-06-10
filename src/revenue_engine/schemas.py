from datetime import date

from pydantic import BaseModel, Field


class ForecastRequest(BaseModel):
    hotel_id: str
    room_type: str
    stay_date: date
    current_bookings: int = Field(ge=0)
    room_capacity: int = Field(gt=0)
    days_until_arrival: int = Field(ge=0)
    base_rate: float = Field(gt=0)
    competitor_rate: float | None = Field(default=None, gt=0)
    event_score: float = Field(default=0.0, ge=0.0, le=1.0)


class ForecastResponse(BaseModel):
    hotel_id: str
    room_type: str
    stay_date: date
    predicted_occupancy: float
    recommended_rate: float
    pricing_reason: str

