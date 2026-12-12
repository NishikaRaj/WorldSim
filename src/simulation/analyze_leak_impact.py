
import pandas as pd

# Load simulation dataset
df = pd.read_csv("outputs/demand_scenario_dataset.csv")

pressure_columns = [
    col for col in df.columns if col.startswith("pressure_")
]

flow_columns = [
    col for col in df.columns if col.startswith("flow_")
]

results = []

# Compare every leak scenario with its matching healthy condition
for _, row in df[df["label"] == "leak"].iterrows():

    healthy = df[
        (df["demand_condition"] == row["demand_condition"]) &
        (df["label"] == "healthy")
    ].iloc[0]

    result = {
        "demand": row["demand_condition"],
        "location": row["leak_location"],
        "severity": row["leak_severity"]
    }

    for col in pressure_columns:
        result[f"delta_{col}"] = row[col] - healthy[col]

    for col in flow_columns:
        result[f"delta_{col}"] = row[col] - healthy[col]

    results.append(result)

impact = pd.DataFrame(results)

print("\n========== AVERAGE PRESSURE CHANGE ==========")

pressure_delta_columns = [
    col for col in impact.columns
    if col.startswith("delta_pressure")
]

print(
    impact.groupby(["location", "severity"])[pressure_delta_columns]
    .mean()
    .round(5)
)

print("\n========== AVERAGE PIPE FLOW CHANGE ==========")

flow_delta_columns = [
    col for col in impact.columns
    if col.startswith("delta_flow")
]

print(
    impact.groupby(["location", "severity"])[flow_delta_columns]
    .mean()
    .round(5)
)

impact.to_csv(
    "outputs/leak_impact_analysis.csv",
    index=False
)

print("\nAnalysis saved to outputs/leak_impact_analysis.csv")
