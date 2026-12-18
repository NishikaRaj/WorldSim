
import numpy as np
import pandas as pd
from pathlib import Path


def generate_demand_data():
    np.random.seed(42)

    # Generate 60 days of hourly timestamps
    timestamps = pd.date_range(
        start="2026-01-01",
        periods=60 * 24,
        freq="h"
    )

    # Base demands from our hydraulic network (m³/s)
    base_demands = {
        "J1": 0.005,
        "J2": 0.004,
        "J3": 0.006,
        "J4": 0.003
    }

    data = {
        "timestamp": timestamps
    }

    for junction, base_demand in base_demands.items():

        hourly_demand = []

        for timestamp in timestamps:

            hour = timestamp.hour
            day = timestamp.day_of_week

            # Daily consumption pattern
            morning_peak = 0.35 * np.exp(
                -((hour - 7) ** 2) / 8
            )

            evening_peak = 0.45 * np.exp(
                -((hour - 19) ** 2) / 10
            )

            night_reduction = 0.35

            daily_multiplier = (
                night_reduction
                + morning_peak
                + evening_peak
            )

            # Weekend demand variation
            weekend_multiplier = (
                1.08 if day >= 5 else 1.0
            )

            # Small random variation
            noise = np.random.normal(1.0, 0.04)

            demand = (
                base_demand
                * daily_multiplier
                * weekend_multiplier
                * noise
            )

            hourly_demand.append(max(demand, 0))

        data[f"demand_{junction}_m3s"] = hourly_demand

    df = pd.DataFrame(data)

    # Calculate total network demand
    demand_columns = [
        f"demand_{junction}_m3s"
        for junction in base_demands
    ]

    df["total_demand_m3s"] = df[demand_columns].sum(axis=1)

    # Save dataset
    output_path = Path("outputs/forecasting/synthetic_demand.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(output_path, index=False)

    print("========== DEMAND DATASET GENERATED ==========")
    print("Dataset shape:", df.shape)
    print("\nFirst five rows:")
    print(df.head())

    print("\nMissing values:", df.isnull().sum().sum())
    print("\nDataset saved to:", output_path)


if __name__ == "__main__":
    generate_demand_data()
