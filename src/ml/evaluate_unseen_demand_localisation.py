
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


# Load original training dataset
original_df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

# Load unseen demand dataset
unseen_df = pd.read_csv("outputs/unseen_demand_dataset.csv")


# Keep only leak scenarios in the original dataset
train_df = original_df[original_df["label"] == "leak"].copy()


# Features used by the localisation model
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

# Training data
X_train = train_df[features]
y_train = train_df["leak_location"]

# Unseen test data
X_test = unseen_df[features]
y_test = unseen_df["leak_location"]


# Build the machine learning pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ))
])


# Train only on the original dataset
print("Training localisation model...")
model.fit(X_train, y_train)

# Save trained model
os.makedirs("models", exist_ok=True)
joblib.dump(model, "models/leak_localisation_model.joblib")

print("Model saved successfully.")


# Evaluate on unseen demand conditions
print("\nEvaluating on unseen demand dataset...")

predictions = model.predict(X_test)


# Evaluation metrics
accuracy = accuracy_score(y_test, predictions)
balanced_accuracy = balanced_accuracy_score(y_test, predictions)
macro_f1 = f1_score(y_test, predictions, average="macro")

print("\n========== UNSEEN DEMAND LOCALISATION RESULTS ==========")

print(f"Accuracy: {accuracy * 100:.2f}%")
print(f"Balanced Accuracy: {balanced_accuracy * 100:.2f}%")
print(f"Macro F1 Score: {macro_f1 * 100:.2f}%")


# Classification report
print("\nCLASSIFICATION REPORT")
print(classification_report(y_test, predictions))


# Confusion matrix
labels = ["J1", "J2", "J3", "J4"]

print("\nCONFUSION MATRIX")
print("Rows = Actual | Columns = Predicted")
print(confusion_matrix(y_test, predictions, labels=labels))


# Evaluate performance by leak severity
results_df = unseen_df.copy()
results_df["predicted_location"] = predictions
results_df["correct_prediction"] = (
    results_df["leak_location"] == results_df["predicted_location"]
)

print("\nACCURACY BY LEAK SEVERITY")

severity_accuracy = (
    results_df.groupby("leak_severity")["correct_prediction"]
    .mean() * 100
)

print(severity_accuracy.round(2))


# Save predictions
output_path = "outputs/unseen_demand_localisation_predictions.csv"
results_df.to_csv(output_path, index=False)

print("\nPredictions saved to:", output_path)
