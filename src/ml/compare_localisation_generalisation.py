
import os
import joblib
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# Load datasets
original_df = pd.read_csv(
    "outputs/randomized_scenario_dataset.csv"
)

extended_df = pd.read_csv(
    "outputs/unseen_demand_dataset.csv"
)

test_df = pd.read_csv(
    "outputs/independent_demand_test.csv"
)


# Keep leak scenarios only
original_df = original_df[
    original_df["label"] == "leak"
].copy()

extended_df = extended_df[
    extended_df["label"] == "leak"
].copy()


# Features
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


# Prepare test data
X_test = test_df[features]
y_test = test_df["leak_location"]


# Model creation function
def create_model():

    return Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        ))
    ])


# Model 1: Original training data
X_original = original_df[features]
y_original = original_df["leak_location"]

original_model = create_model()

print("Training original model...")
original_model.fit(X_original, y_original)


# Model 2: Extended training data
combined_df = pd.concat(
    [original_df, extended_df],
    ignore_index=True
)

X_extended = combined_df[features]
y_extended = combined_df["leak_location"]

extended_model = create_model()

print("Training extended model...")
extended_model.fit(X_extended, y_extended)


# Save models
os.makedirs("models", exist_ok=True)

joblib.dump(
    original_model,
    "models/localisation_original_model.joblib"
)

joblib.dump(
    extended_model,
    "models/localisation_extended_model.joblib"
)


# Evaluation function
def evaluate_model(name, model):

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    balanced_accuracy = balanced_accuracy_score(
        y_test, predictions
    )
    macro_f1 = f1_score(
        y_test, predictions, average="macro"
    )

    print(f"\n========== {name} ==========")

    print(f"Accuracy: {accuracy * 100:.2f}%")
    print(
        f"Balanced Accuracy: "
        f"{balanced_accuracy * 100:.2f}%"
    )
    print(f"Macro F1: {macro_f1 * 100:.2f}%")

    print("\nClassification Report:")
    print(classification_report(y_test, predictions))

    print("\nConfusion Matrix:")
    print(
        confusion_matrix(
            y_test,
            predictions,
            labels=["J1", "J2", "J3", "J4"]
        )
    )

    return {
        "model": name,
        "accuracy": accuracy * 100,
        "balanced_accuracy": balanced_accuracy * 100,
        "macro_f1": macro_f1 * 100
    }


# Evaluate both models on the same independent test set
results = []

results.append(
    evaluate_model("ORIGINAL MODEL", original_model)
)

results.append(
    evaluate_model("EXTENDED MODEL", extended_model)
)


# Compare results
results_df = pd.DataFrame(results)

print("\n========== FINAL MODEL COMPARISON ==========")
print(results_df.round(2).to_string(index=False))


# Save comparison
results_df.to_csv(
    "outputs/localisation_generalisation_comparison.csv",
    index=False
)

print(
    "\nComparison saved to: "
    "outputs/localisation_generalisation_comparison.csv"
)

print("\nBoth models saved successfully.")
