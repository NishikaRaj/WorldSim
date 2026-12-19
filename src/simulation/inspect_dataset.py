
import pandas as pd

# Load generated dataset
df = pd.read_csv("outputs/initial_scenario_dataset.csv")

print("\n========== WORLDSIM DATASET INSPECTION ==========")

print("\n1. DATASET DIMENSIONS")
print(df.shape)

print("\n2. COLUMN NAMES")
print(df.columns.tolist())

print("\n3. FIRST FIVE ROWS")
print(df.head().to_string(index=False))

print("\n4. MISSING VALUES")
print(df.isnull().sum())

print("\n5. LEAKAGE STATISTICS")
print(
    df.groupby(["leak_location", "leak_severity"])
    ["leak_flow_Lps"]
    .mean()
)

print("\n6. PRESSURE MEASUREMENTS")
pressure_columns = [
    col for col in df.columns
    if col.startswith("pressure_")
]
print(df[pressure_columns].describe())

print("\n========== INSPECTION COMPLETE ==========")
