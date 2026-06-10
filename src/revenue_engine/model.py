from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from revenue_engine.features import (
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES,
    build_kaggle_training_frame,
)


def build_pipeline() -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            ("categories", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL_FEATURES),
            ("numbers", "passthrough", NUMERIC_FEATURES),
        ]
    )
    model = HistGradientBoostingRegressor(
        learning_rate=0.06,
        max_iter=250,
        l2_regularization=0.05,
        random_state=42,
    )
    return Pipeline([("preprocess", preprocessor), ("model", model)])


def train_model(data_path: Path, model_path: Path) -> dict[str, float]:
    bookings = pd.read_csv(data_path)
    features, target = build_kaggle_training_frame(bookings)

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        target,
        test_size=0.2,
        random_state=42,
    )

    pipeline = build_pipeline()
    pipeline.fit(x_train, y_train)

    predictions = pipeline.predict(x_test).clip(0, 1)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path)

    return {
        "mae": round(float(mean_absolute_error(y_test, predictions)), 4),
        "r2": round(float(r2_score(y_test, predictions)), 4),
        "training_rows": float(len(features)),
        "source_rows": float(len(bookings)),
    }


def load_model(model_path: Path):
    return joblib.load(model_path)

