from datetime import date

import pandas as pd


NUMERIC_FEATURES = [
    "current_occupancy",
    "days_until_arrival",
    "day_of_week",
    "month",
    "base_rate",
    "competitor_rate",
    "event_score",
]

CATEGORICAL_FEATURES = ["hotel_id", "room_type"]
FEATURE_COLUMNS = NUMERIC_FEATURES + CATEGORICAL_FEATURES
TARGET_COLUMN = "final_occupancy"

MONTH_LOOKUP = {
    "January": 1,
    "February": 2,
    "March": 3,
    "April": 4,
    "May": 5,
    "June": 6,
    "July": 7,
    "August": 8,
    "September": 9,
    "October": 10,
    "November": 11,
    "December": 12,
}


def build_feature_row(
    hotel_id: str,
    room_type: str,
    stay_date: date,
    current_bookings: int,
    room_capacity: int,
    days_until_arrival: int,
    base_rate: float,
    competitor_rate: float | None,
    event_score: float,
) -> pd.DataFrame:
    stay_timestamp = pd.Timestamp(stay_date)
    effective_competitor_rate = competitor_rate if competitor_rate is not None else base_rate

    return pd.DataFrame(
        [
            {
                "hotel_id": hotel_id,
                "room_type": room_type,
                "current_occupancy": current_bookings / room_capacity,
                "days_until_arrival": days_until_arrival,
                "day_of_week": stay_timestamp.dayofweek,
                "month": stay_timestamp.month,
                "base_rate": base_rate,
                "competitor_rate": effective_competitor_rate,
                "event_score": event_score,
            }
        ],
        columns=FEATURE_COLUMNS,
    )


def kaggle_arrival_date(frame: pd.DataFrame) -> pd.Series:
    month_number = frame["arrival_date_month"].map(MONTH_LOOKUP)
    return pd.to_datetime(
        {
            "year": frame["arrival_date_year"],
            "month": month_number,
            "day": frame["arrival_date_day_of_month"],
        },
        errors="coerce",
    )


def build_kaggle_training_frame(bookings: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    required_columns = {
        "hotel",
        "is_canceled",
        "lead_time",
        "arrival_date_year",
        "arrival_date_month",
        "arrival_date_day_of_month",
        "reserved_room_type",
        "adr",
    }
    missing = required_columns - set(bookings.columns)
    if missing:
        missing_list = ", ".join(sorted(missing))
        raise ValueError(f"Kaggle hotel dataset is missing required columns: {missing_list}")

    frame = bookings.copy()
    frame["stay_date"] = kaggle_arrival_date(frame)
    frame = frame.dropna(subset=["stay_date", "adr", "lead_time", "reserved_room_type", "hotel"])
    frame = frame[frame["adr"] > 0]
    frame["lead_time"] = frame["lead_time"].clip(lower=0)
    frame["booking_snapshot_date"] = frame["stay_date"] - pd.to_timedelta(frame["lead_time"], unit="D")
    frame["hotel_id"] = frame["hotel"].astype(str)
    frame["room_type"] = frame["reserved_room_type"].astype(str)
    frame["is_active_booking"] = 1 - frame["is_canceled"].astype(int)

    group_keys = ["hotel_id", "room_type", "stay_date"]
    final_counts = (
        frame.groupby(group_keys, observed=True)["is_active_booking"]
        .sum()
        .rename("final_bookings")
        .reset_index()
    )
    capacity = (
        final_counts.groupby(["hotel_id", "room_type"], observed=True)["final_bookings"]
        .quantile(0.98)
        .clip(lower=1)
        .rename("capacity_proxy")
        .reset_index()
    )
    frame = frame.merge(final_counts, on=group_keys, how="left").merge(
        capacity,
        on=["hotel_id", "room_type"],
        how="left",
    )

    active = frame[frame["is_active_booking"] == 1].sort_values(
        ["hotel_id", "room_type", "stay_date", "booking_snapshot_date"]
    )
    active["current_bookings"] = active.groupby(group_keys, observed=True).cumcount() + 1

    training = active.copy()
    training["current_occupancy"] = training["current_bookings"] / training["capacity_proxy"]
    training["final_occupancy"] = training["final_bookings"] / training["capacity_proxy"]
    training["days_until_arrival"] = training["lead_time"]
    training["day_of_week"] = training["stay_date"].dt.dayofweek
    training["month"] = training["stay_date"].dt.month
    training["base_rate"] = training["adr"].clip(lower=1)
    training["competitor_rate"] = training["base_rate"]
    training["event_score"] = training["month"].isin([7, 8, 12]).astype(float) * 0.35

    training["current_occupancy"] = training["current_occupancy"].clip(0, 1)
    training["final_occupancy"] = training["final_occupancy"].clip(0, 1)

    return training[FEATURE_COLUMNS], training[TARGET_COLUMN]

