
import numpy as np
import pandas as pd
from pathlib import Path


# Load the randomized hydraulic dataset
df = pd.read_csv("outputs/randomized_scenario_dataset.csv")


# Select only sensor-based input features
FEATURES = [
    "pressure_J1_m",
    "pressure_J2_m",
    "pressure_J3_m",
    "pressure_J4_m",
    "flow_P1_Lps",
    "flow_P2_Lps",
    "flow_P3_Lps",
    "flow_P4_Lps",
    "flow_P5_Lps"
]

TARGET = "label"


# Check that required columns exist
required_columns = FEATURES + [TARGET]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing columns: {missing_columns}")


# Create ML dataset
ml_df = df[FEATURES + [TARGET]].copy()


# Data quality checks
missing_values = ml_df.isnull().sum().sum()

numeric_values = ml_df[FEATURES].to_numpy()
all_finite = np.isfinite(numeric_values).all()

if missing_values > 0:
    raise ValueError("Dataset contains missing values.")

if not all_finite:
    raise ValueError("Dataset contains non-finite numeric values.")


# Check target labels
valid_labels = {"healthy", "leak"}

if not set(ml_df[TARGET].unique()).issubset(valid_labels):
    raise ValueError("Unexpected target labels found.")


# Save prepared dataset
output_path = Path("outputs/ml_dataset.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

ml_df.to_csv(output_path, index=False)


# Summary
print("\n========== WORLDSIM ML DATASET ==========")

print("\nDataset shape:", ml_df.shape)

print("\nInput features:")
for feature in FEATURES:
    print("-", feature)

print("\nTarget variable:", TARGET)

print("\nClass distribution:")
print(ml_df[TARGET].value_counts())

print("\nMissing values:", missing_values)
print("All numeric values finite:", all_finite)

print("\nPrepared dataset saved to:", output_path)
print("\n========== DATA PREPARATION COMPLETE ==========")
