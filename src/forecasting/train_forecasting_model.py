
import pandas as pd
import numpy as np

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

import joblib
from pathlib import Path


# Load prepared dataset
df = pd.read_csv("outputs/forecasting/forecasting_dataset.csv")

# Features and target
features = [
    "hour",
    "day_of_week",
    "lag_1",
    "lag_24",
    "lag_168"
]

X = df[features]
y = df["total_demand_m3s"]

# Chronological train-test split (80:20)
split_index = int(len(df) * 0.8)

X_train = X.iloc[:split_index]
X_test = X.iloc[split_index:]

y_train = y.iloc[:split_index]
y_test = y.iloc[split_index:]

# Baseline predictions
naive_predictions = X_test["lag_1"]
seasonal_predictions = X_test["lag_24"]

# Train Random Forest
model = RandomForestRegressor(
    n_estimators=300,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)


# Evaluation function
def evaluate_model(name, actual, predicted):

    mae = mean_absolute_error(actual, predicted)

    rmse = np.sqrt(
        mean_squared_error(actual, predicted)
    )

    print(f"\n{name}")
    print(f"MAE:  {mae:.6f} m³/s")
    print(f"RMSE: {rmse:.6f} m³/s")

    return {
        "model": name,
        "MAE": mae,
        "RMSE": rmse
    }


print("========== DEMAND FORECASTING RESULTS ==========")

results = []

results.append(
    evaluate_model("Naive Forecast", y_test, naive_predictions)
)

results.append(
    evaluate_model("Seasonal Naive Forecast", y_test, seasonal_predictions)
)

results.append(
    evaluate_model("Random Forest", y_test, predictions)
)

# Save metrics
results_df = pd.DataFrame(results)

Path("outputs/forecasting").mkdir(
    parents=True,
    exist_ok=True
)

results_df.to_csv(
    "outputs/forecasting/model_comparison.csv",
    index=False
)

# Save predictions
prediction_df = pd.DataFrame({
    "actual_demand": y_test.values,
    "naive_prediction": naive_predictions.values,
    "seasonal_prediction": seasonal_predictions.values,
    "random_forest_prediction": predictions
})

prediction_df.to_csv(
    "outputs/forecasting/predictions.csv",
    index=False
)

# Save trained model
Path("models").mkdir(exist_ok=True)

joblib.dump(
    model,
    "models/demand_forecasting_model.joblib"
)

print("\nModel comparison saved.")
print("Predictions saved.")
print("Trained model saved.")
