import pandas as pd

from revenue_engine.features import build_kaggle_training_frame


def test_builds_training_frame_from_kaggle_schema():
    raw = pd.DataFrame(
        [
            {
                "hotel": "City Hotel",
                "is_canceled": 0,
                "lead_time": 10,
                "arrival_date_year": 2017,
                "arrival_date_month": "July",
                "arrival_date_day_of_month": 4,
                "reserved_room_type": "A",
                "adr": 120,
            },
            {
                "hotel": "City Hotel",
                "is_canceled": 0,
                "lead_time": 4,
                "arrival_date_year": 2017,
                "arrival_date_month": "July",
                "arrival_date_day_of_month": 4,
                "reserved_room_type": "A",
                "adr": 125,
            },
            {
                "hotel": "City Hotel",
                "is_canceled": 1,
                "lead_time": 2,
                "arrival_date_year": 2017,
                "arrival_date_month": "July",
                "arrival_date_day_of_month": 4,
                "reserved_room_type": "A",
                "adr": 115,
            },
        ]
    )

    features, target = build_kaggle_training_frame(raw)

    assert len(features) == 2
    assert target.max() <= 1
    assert set(["hotel_id", "room_type", "current_occupancy"]).issubset(features.columns)

