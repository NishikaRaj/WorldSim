
import pandas as pd

# Load predictions
df = pd.read_csv(
    "outputs/unseen_demand_localisation_predictions.csv"
)

# Identify incorrect predictions
df["correct_prediction"] = (
    df["leak_location"] == df["predicted_location"]
)

errors = df[~df["correct_prediction"]].copy()

print("\n========== UNSEEN DEMAND ERROR ANALYSIS ==========")

print("\nTotal scenarios:", len(df))
print("Correct predictions:", df["correct_prediction"].sum())
print("Incorrect predictions:", len(errors))


# 1. Errors by actual leak location
print("\nERRORS BY ACTUAL LEAK LOCATION")
print(errors["leak_location"].value_counts().sort_index())


# 2. Errors by predicted location
print("\nERRORS BY PREDICTED LOCATION")
print(errors["predicted_location"].value_counts().sort_index())


# 3. Errors by severity
print("\nERRORS BY LEAK SEVERITY")
print(errors["leak_severity"].value_counts().sort_index())


# 4. Error rate by severity
print("\nERROR RATE BY LEAK SEVERITY (%)")

severity_error_rate = (
    df.groupby("leak_severity")["correct_prediction"]
    .apply(lambda x: (~x).mean() * 100)
)

print(severity_error_rate.round(2))


# 5. Compare demand multipliers
demand_columns = [
    "demand_multiplier_J1",
    "demand_multiplier_J2",
    "demand_multiplier_J3",
    "demand_multiplier_J4"
]

print("\nAVERAGE DEMAND MULTIPLIERS")

print(
    df.groupby("correct_prediction")[demand_columns]
    .mean()
    .round(3)
)


# 6. Add demand type columns BEFORE creating error subsets
for junction in ["J1", "J2", "J3", "J4"]:

    column = f"demand_multiplier_{junction}"

    df[f"{junction}_demand_type"] = df[column].apply(
        lambda x: "Low" if x < 0.7 else "High"
    )

# Refresh errors with the new columns
errors = df[~df["correct_prediction"]].copy()


# 7. Errors by demand type
for junction in ["J1", "J2", "J3", "J4"]:

    column = f"{junction}_demand_type"

    print(f"\nERRORS BY {junction} DEMAND TYPE")

    print(
        pd.crosstab(
            errors[column],
            errors["leak_location"]
        )
    )


# 8. Error rates by demand type
for junction in ["J1", "J2", "J3", "J4"]:

    column = f"{junction}_demand_type"

    print(f"\nERROR RATE BY {junction} DEMAND TYPE (%)")

    error_rates = (
        df.groupby(column)["correct_prediction"]
        .apply(lambda x: (~x).mean() * 100)
    )

    print(error_rates.round(2))


# 9. Display incorrect scenarios
print("\nINCORRECT PREDICTIONS")

columns_to_show = [
    "scenario_id",
    "leak_location",
    "predicted_location",
    "leak_severity",
    "leak_flow_Lps"
] + demand_columns

print(errors[columns_to_show].to_string(index=False))


# 10. Save errors
output_path = "outputs/unseen_demand_errors.csv"
errors.to_csv(output_path, index=False)

print("\nError analysis saved to:", output_path)
