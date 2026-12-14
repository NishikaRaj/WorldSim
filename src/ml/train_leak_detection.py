
import pandas as pd
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    balanced_accuracy_score
)


# Load prepared dataset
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


# Split into training and testing data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# Build the ML pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ))
])


# Train the model
print("\nTraining Logistic Regression...")
model.fit(X_train, y_train)


# Generate predictions
predictions = model.predict(X_test)


# Evaluate performance
print("\n========== WORLDSIM LEAK DETECTION ==========")

print("\nTraining samples:", len(X_train))
print("Testing samples:", len(X_test))

print("\nCONFUSION MATRIX")
print(confusion_matrix(
    y_test,
    predictions,
    labels=["healthy", "leak"]
))

print("\nCLASSIFICATION REPORT")
print(classification_report(
    y_test,
    predictions,
    labels=["healthy", "leak"],
    zero_division=0
))

print(
    "Balanced Accuracy:",
    round(balanced_accuracy_score(y_test, predictions) * 100, 2),
    "%"
)


# Save trained model
output_path = Path("models/leak_detection_logistic_regression.joblib")
output_path.parent.mkdir(parents=True, exist_ok=True)

joblib.dump(model, output_path)

print("\nModel saved to:", output_path)
print("\n========== TRAINING COMPLETE ==========")
