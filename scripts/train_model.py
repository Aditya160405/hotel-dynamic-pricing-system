from pathlib import Path

from revenue_engine.model import train_model


DATA_PATH = Path("data/hotel_bookings.csv")
MODEL_PATH = Path("models/occupancy_model.joblib")


def main() -> None:
    if not DATA_PATH.exists():
        raise SystemExit(
            ""Missing data/hotel_bookings.csv. Place the dataset in the data directory before training."
        )

    metrics = train_model(DATA_PATH, MODEL_PATH)
    print(f"Saved trained model to {MODEL_PATH}")
    print(f"MAE: {metrics['mae']}")
    print(f"R2: {metrics['r2']}")
    print(f"Training rows: {int(metrics['training_rows'])}")
    print(f"Source rows: {int(metrics['source_rows'])}")


if __name__ == "__main__":
    main()

