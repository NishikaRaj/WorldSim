
import pandas as pd
import joblib
from pathlib import Path

# Load historical demand data
df = pd.read_csv("outputs/forecasting/synthetic_demand.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values("timestamp")

# Load trained model
model = joblib.load("models/demand_forecasting_model.joblib")

# Keep historical demand values
history = list(df["total_demand_m3s"].values)

# Last recorded timestamp
last_timestamp = df["timestamp"].iloc[-1]

future_predictions = []

# Forecast next 24 hours
for step in range(1, 25):

    future_timestamp = last_timestamp + pd.Timedelta(hours=step)

    hour = future_timestamp.hour
    day_of_week = future_timestamp.day_of_week

    # Construct forecasting features
    features = pd.DataFrame([{
        "hour": hour,
        "day_of_week": day_of_week,
        "lag_1": history[-1],
        "lag_24": history[-24],
        "lag_168": history[-168]
    }])

    # Predict next hour
    predicted_demand = model.predict(features)[0]

    future_predictions.append({
        "timestamp": future_timestamp,
        "predicted_demand_m3s": predicted_demand
    })

    # Add prediction to history for recursive forecasting
    history.append(predicted_demand)


# Save forecast
forecast_df = pd.DataFrame(future_predictions)

output_path = Path("outputs/forecasting/next_24_hours.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

forecast_df.to_csv(output_path, index=False)

print("========== NEXT 24 HOURS FORECAST ==========")
print(forecast_df.to_string(index=False))

print("\nAverage predicted demand:",
      forecast_df["predicted_demand_m3s"].mean(), "m³/s")

print("\nForecast saved to:", output_path)
