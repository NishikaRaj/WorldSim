
import pandas as pd

# Load the 27-scenario dataset
df = pd.read_csv("outputs/demand_scenario_dataset.csv")

# Calculate water entering the network
df["inflow_Lps"] = df["flow_P1_Lps"]

# Calculate the difference between inflow and total demand
df["mass_balance_error_Lps"] = (
    df["inflow_Lps"] - df["total_demand_Lps"]
)

# Absolute error
df["absolute_error_Lps"] = (
    df["mass_balance_error_Lps"].abs()
)

# Define numerical tolerance
tolerance = 0.01  # L/s

df["validation_status"] = df["absolute_error_Lps"].apply(
    lambda error: "PASS" if error <= tolerance else "FAIL"
)

print("\n========== MASS CONSERVATION VALIDATION ==========")

print("\nScenario-wise results:")

print(
    df[
        [
            "scenario_id",
            "demand_condition",
            "leak_location",
            "inflow_Lps",
            "total_demand_Lps",
            "mass_balance_error_Lps",
            "validation_status"
        ]
    ].round(6).to_string(index=False)
)

print("\n========== VALIDATION SUMMARY ==========")

print("Total scenarios:", len(df))
print("Passed:", (df["validation_status"] == "PASS").sum())
print("Failed:", (df["validation_status"] == "FAIL").sum())

print(
    "Maximum absolute error:",
    round(df["absolute_error_Lps"].max(), 8),
    "L/s"
)

# Save validation results
output_path = "outputs/mass_balance_validation.csv"

df.to_csv(output_path, index=False)

print("\nValidation results saved to:", output_path)
