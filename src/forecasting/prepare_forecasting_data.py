
import pandas as pd

# Load generated demand data
df = pd.read_csv("outputs/forecasting/synthetic_demand.csv")

df["timestamp"] = pd.to_datetime(df["timestamp"])

# Sort chronologically
df = df.sort_values("timestamp").copy()

# Extract time features
df["hour"] = df["timestamp"].dt.hour
df["day_of_week"] = df["timestamp"].dt.day_of_week

# Historical demand features
df["lag_1"] = df["total_demand_m3s"].shift(1)
df["lag_24"] = df["total_demand_m3s"].shift(24)
df["lag_168"] = df["total_demand_m3s"].shift(168)

# Remove rows with missing lag values
df = df.dropna().reset_index(drop=True)

# Save prepared dataset
df.to_csv(
    "outputs/forecasting/forecasting_dataset.csv",
    index=False
)

print("========== FORECASTING DATA PREPARED ==========")
print("Dataset shape:", df.shape)
print("\nFeatures:")
print(df[[
    "hour",
    "day_of_week",
    "lag_1",
    "lag_24",
    "lag_168"
]].head())

print("\nMissing values:", df.isnull().sum().sum())
