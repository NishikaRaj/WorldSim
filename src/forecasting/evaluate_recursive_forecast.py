import pandas as pd
import numpy as np
import joblib

from sklearn.metrics import mean_absolute_error, mean_squared_error


# Load historical demand data
df = pd.read_csv("outputs/forecasting/synthetic_demand.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp").reset_index(drop=True)

# Load trained forecasting model
model = joblib.load("models/demand_forecasting_model.joblib")

# Forecasting features
features = [
    "hour",
    "day_of_week",
    "lag_1",
    "lag_24",
    "lag_168"
]

# Generate calendar features
df["hour"] = df["timestamp"].dt.hour
df["day_of_week"] = df["timestamp"].dt.dayofweek

# Reserve the final 7 days for evaluation
test_start = len(df) - 168

history = list(df["total_demand_m3s"].iloc[:test_start])
actual_values = df["total_demand_m3s"].iloc[test_start:].values

predictions = []

# Recursive forecasting
for i in range(168):

    current_time = df["timestamp"].iloc[test_start + i]

    input_data = pd.DataFrame([{
        "hour": current_time.hour,
        "day_of_week": current_time.dayofweek,
        "lag_1": history[-1],
        "lag_24": history[-24],
        "lag_168": history[-168]
    }])

    prediction = model.predict(input_data[features])[0]

    predictions.append(prediction)

    # Add prediction instead of actual future demand
    history.append(prediction)


# Evaluate predictions
mae = mean_absolute_error(actual_values, predictions)
rmse = np.sqrt(mean_squared_error(actual_values, predictions))

print("\n========== RECURSIVE FORECAST EVALUATION ==========")
print(f"Evaluation period: 7 days")
print(f"Forecast steps: {len(predictions)} hours")
print(f"MAE: {mae:.6f} m3/s")
print(f"RMSE: {rmse:.6f} m3/s")

# Save predictions
results = pd.DataFrame({
    "timestamp": df["timestamp"].iloc[test_start:].values,
    "actual_demand_m3s": actual_values,
    "predicted_demand_m3s": predictions
})

results.to_csv(
    "outputs/forecasting/recursive_forecast_evaluation.csv",
    index=False
)

print("\nSaved recursive evaluation results.")