# Hotel Revenue Intelligence

A general-purpose hotel occupancy prediction and dynamic pricing project for a hospitality technology application. It forecasts future room occupancy, estimates demand pressure, and recommends nightly rates using configurable business rules.

The project is intentionally platform-neutral. It can connect to any property management, booking, distribution, or channel system through adapter modules without being tied to one vendor.

## Features

- Forecast occupancy for a hotel by stay date and room type.
- Train a supervised model from the Kaggle Hotel Booking Demand dataset.
- Generate price recommendations from demand, booking pace, seasonality, and competitor signals.
- Apply guardrails such as minimum price, maximum price, and maximum daily price movement.
- Present forecasts through a polished Streamlit dashboard.
- Expose predictions through a FastAPI service.
- Keep integration logic separate from forecasting and pricing logic.

## Project Structure

```text
hotel-revenue-intelligence/
  data/
    hotel_bookings.csv
  models/
    occupancy_model.joblib
  streamlit_app.py
  frontend/
    index.html
    assets/
      app.js
      styles.css
  scripts/
    download_kaggle_dataset.py
    train_model.py
  src/
    revenue_engine/
      api.py
      channel_adapter.py
      config.py
      features.py
      model.py
      pricing.py
      schemas.py
  tests/
    test_pricing.py
  requirements.txt
  README.md
```

## Quick Start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
python scripts\download_kaggle_dataset.py
python scripts\train_model.py
streamlit run streamlit_app.py
```

Then open:

```text
http://localhost:8501/
```

The FastAPI service is still available if you want an API-first demo:

```bash
uvicorn revenue_engine.api:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Example Prediction Request

```json
{
  "hotel_id": "City Hotel",
  "room_type": "A",
  "stay_date": "2026-07-15",
  "current_bookings": 68,
  "room_capacity": 100,
  "days_until_arrival": 34,
  "base_rate": 140.0,
  "competitor_rate": 155.0,
  "event_score": 0.4
}
```

## Kaggle Training Dataset

The model uses the public Kaggle Hotel Booking Demand dataset:

```text
jessemostipak/hotel-booking-demand
```

The raw dataset does not include a direct room-capacity field, so the project derives a supervised occupancy target from historical booking records:

- Non-canceled bookings are grouped by hotel, room type, and stay date.
- A capacity proxy is estimated from each hotel and room type's historical high-demand days.
- Booking snapshots are reconstructed from `arrival_date - lead_time`.
- The model predicts final occupancy as `final_bookings / capacity_proxy`.

After training in this workspace, the model produced:

```text
MAE: 0.0896
R2: 0.7162
Training rows: 73,419
Source rows: 119,390
```

## Example Response

```json
{
  "hotel_id": "HTL-001",
  "room_type": "DELUXE",
  "stay_date": "2026-07-15",
  "predicted_occupancy": 0.78,
  "recommended_rate": 166.6,
  "pricing_reason": "High expected demand with competitor support"
}
```

## Data You Can Use

For a production deployment, improve the model with:

- Historical bookings by stay date.
- Cancellation and no-show history.
- Room capacity and out-of-order inventory.
- Lead time and booking pace.
- Day of week, month, holidays, and local events.
- Competitor price signals where available.
- Current on-the-books reservations.

## Application Positioning

This can be presented as a revenue optimization module for hotel applications. It is not branded around any single travel technology provider, which makes it reusable for property management systems, central reservation systems, booking engines, and distribution integrations.
