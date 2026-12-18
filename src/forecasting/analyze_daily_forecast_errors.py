import pandas as pd
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error

# Load recursive forecast results
df = pd.read_csv(
    "outputs/forecasting/recursive_forecast_evaluation.csv"
)

df["timestamp"] = pd.to_datetime(df["timestamp"])

# Calculate prediction errors
df["error"] = (
    df["actual_demand_m3s"] -
    df["predicted_demand_m3s"]
)

df["absolute_error"] = df["error"].abs()

# Group results by day
df["date"] = df["timestamp"].dt.date

daily_results = []

for date, group in df.groupby("date"):

    mae = mean_absolute_error(
        group["actual_demand_m3s"],
        group["predicted_demand_m3s"]
    )

    rmse = np.sqrt(
        mean_squared_error(
            group["actual_demand_m3s"],
            group["predicted_demand_m3s"]
        )
    )

    max_error = group["absolute_error"].max()

    daily_results.append({
        "date": date,
        "MAE_m3s": mae,
        "RMSE_m3s": rmse,
        "Maximum_Error_m3s": max_error
    })

# Create daily report
results = pd.DataFrame(daily_results)

print("\n========== DAILY FORECAST ERROR ANALYSIS ==========")
print(results.to_string(index=False))

# Overall evaluation
overall_mae = mean_absolute_error(
    df["actual_demand_m3s"],
    df["predicted_demand_m3s"]
)

overall_rmse = np.sqrt(
    mean_squared_error(
        df["actual_demand_m3s"],
        df["predicted_demand_m3s"]
    )
)

print("\n========== OVERALL PERFORMANCE ==========")
print(f"Overall MAE: {overall_mae:.6f} m3/s")
print(f"Overall RMSE: {overall_rmse:.6f} m3/s")
print(
    f"Maximum absolute error: "
    f"{df['absolute_error'].max():.6f} m3/s"
)

# Save report
results.to_csv(
    "outputs/forecasting/daily_forecast_errors.csv",
    index=False
)

print("\nDaily error report saved successfully.")