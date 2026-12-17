
import joblib
import pandas as pd

from sklearn.metrics import accuracy_score


# Load independent test dataset
test_df = pd.read_csv(
    "outputs/independent_demand_test.csv"
)

# Load both saved models
original_model = joblib.load(
    "models/localisation_original_model.joblib"
)

extended_model = joblib.load(
    "models/localisation_extended_model.joblib"
)

features = [
    "pressure_J1_m",
    "pressure_J2_m",
    "pressure_J3_m",
    "pressure_J4_m",
    "flow_P1_Lps",
    "flow_P2_Lps",
    "flow_P3_Lps",
    "flow_P4_Lps",
    "flow_P5_Lps",
    "demand_multiplier_J1",
    "demand_multiplier_J2",
    "demand_multiplier_J3",
    "demand_multiplier_J4"
]

X_test = test_df[features]
y_test = test_df["leak_location"]


# Generate predictions
original_predictions = original_model.predict(X_test)
extended_predictions = extended_model.predict(X_test)


# Store predictions
results = test_df.copy()

results["original_prediction"] = original_predictions
results["extended_prediction"] = extended_predictions

results["original_correct"] = (
    results["original_prediction"] == results["leak_location"]
)

results["extended_correct"] = (
    results["extended_prediction"] == results["leak_location"]
)


print("\n========== SEVERITY-WISE MODEL COMPARISON ==========")

severity_results = results.groupby("leak_severity").agg(
    original_accuracy=("original_correct", "mean"),
    extended_accuracy=("extended_correct", "mean"),
    original_correct=("original_correct", "sum"),
    extended_correct=("extended_correct", "sum"),
    total_scenarios=("leak_location", "size")
)

severity_results["original_accuracy"] *= 100
severity_results["extended_accuracy"] *= 100

print(severity_results.round(2))


# Calculate overall improvement
print("\n========== OVERALL IMPROVEMENT ==========")

original_accuracy = accuracy_score(
    y_test, original_predictions
) * 100

extended_accuracy = accuracy_score(
    y_test, extended_predictions
) * 100

print(f"Original model: {original_accuracy:.2f}%")
print(f"Extended model: {extended_accuracy:.2f}%")

print(
    f"Improvement: "
    f"{extended_accuracy - original_accuracy:.2f} percentage points"
)


# Find scenarios where the original failed but extended succeeded
improved_cases = results[
    (~results["original_correct"]) &
    (results["extended_correct"])
]

# Find scenarios where the extended model failed
extended_errors = results[
    ~results["extended_correct"]
]

print("\nCases corrected by extended model:", len(improved_cases))
print("Extended model errors:", len(extended_errors))

# Save detailed results
results.to_csv(
    "outputs/extended_model_severity_analysis.csv",
    index=False
)

extended_errors.to_csv(
    "outputs/extended_model_errors.csv",
    index=False
)

print("\nDetailed results saved successfully.")
