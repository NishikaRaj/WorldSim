
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    balanced_accuracy_score
)

# Load dataset
df = pd.read_csv("outputs/ml_dataset.csv")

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

X = df[FEATURES]
y = df["label"]

# Use exactly the same split as previous experiments
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Build Random Forest
model = RandomForestClassifier(
    n_estimators=300,
    class_weight="balanced",
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

# Train
print("\nTraining Random Forest...")
model.fit(X_train, y_train)

# Predict
predictions = model.predict(X_test)

# Evaluate
print("\n========== WORLDSIM RANDOM FOREST ==========")

print("\nConfusion Matrix:")
print(confusion_matrix(
    y_test,
    predictions,
    labels=["healthy", "leak"]
))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predictions,
    labels=["healthy", "leak"],
    zero_division=0
))

print(
    "\nBalanced Accuracy:",
    round(
        balanced_accuracy_score(y_test, predictions) * 100,
        2
    ),
    "%"
)

# Feature importance
importance = pd.DataFrame({
    "feature": FEATURES,
    "importance": model.feature_importances_
}).sort_values(
    by="importance",
    ascending=False
)

print("\nFEATURE IMPORTANCE:")
print(importance.to_string(index=False))

# Save model
output_path = Path(
    "models/leak_detection_random_forest.joblib"
)
output_path.parent.mkdir(parents=True, exist_ok=True)

joblib.dump(model, output_path)

print("\nModel saved to:", output_path)
print("\n========== TRAINING COMPLETE ==========")
