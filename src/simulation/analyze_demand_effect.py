import pandas as pd

# Load simulation dataset
df = pd.read_csv("outputs/demand_scenario_dataset.csv")

# Select healthy scenarios only
healthy = df[df["label"] == "healthy"].copy()

pressure_columns = [
    "pressure_J1_m",
    "pressure_J2_m",
    "pressure_J3_m",
    "pressure_J4_m"
]

flow_columns = [
    "flow_P1_Lps",
    "flow_P2_Lps",
    "flow_P3_Lps",
    "flow_P4_Lps",
    "flow_P5_Lps"
]

print("\n========== HEALTHY NETWORK: PRESSURE ANALYSIS ==========")

print(
    healthy.groupby("demand_condition")[pressure_columns]
    .mean()
    .round(3)
)

print("\n========== HEALTHY NETWORK: PIPE FLOW ANALYSIS ==========")

print(
    healthy.groupby("demand_condition")[flow_columns]
    .mean()
    .round(3)
)

print("\n========== DEMAND ANALYSIS COMPLETE ==========")