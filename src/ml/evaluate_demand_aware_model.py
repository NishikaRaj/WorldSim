
import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    balanced_accuracy_score
)

df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

FEATURES = [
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

X = df[FEATURES]
y = df["label"]

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ))
])

# Each sample is predicted by a model that did not train on it
predictions = cross_val_predict(
    model,
    X,
    y,
    cv=cv
)

print("\n========== DEMAND-AWARE MODEL EVALUATION ==========")

print("\nConfusion Matrix:")
print(confusion_matrix(
    y,
    predictions,
    labels=["healthy", "leak"]
))

print("\nClassification Report:")
print(classification_report(
    y,
    predictions,
    labels=["healthy", "leak"],
    zero_division=0
))

score = balanced_accuracy_score(y, predictions)

print(f"\nBalanced Accuracy: {score * 100:.2f}%")

print("\n========== EVALUATION COMPLETE ==========")
# ==========================================
# SAVE FINAL DEMAND-AWARE MODEL
# ==========================================

print("\n========== SAVING FINAL MODEL ==========")

# Train final model on the complete dataset
model.fit(X, y)

# Create models directory
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

# Save trained pipeline
model_path = MODEL_DIR / "leak_detection_demand_aware.joblib"

joblib.dump(model, model_path)

print(f"Model saved successfully: {model_path}")
print("Training samples:", len(X))
print("Features:", len(FEATURES))
