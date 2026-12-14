
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.dummy import DummyClassifier
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    balanced_accuracy_score
)

df = pd.read_csv("outputs/ml_dataset.csv")

FEATURES = [
    "pressure_J1_m", "pressure_J2_m",
    "pressure_J3_m", "pressure_J4_m",
    "flow_P1_Lps", "flow_P2_Lps",
    "flow_P3_Lps", "flow_P4_Lps",
    "flow_P5_Lps"
]

X = df[FEATURES]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Baseline: always predict the majority class
model = DummyClassifier(strategy="most_frequent")
model.fit(X_train, y_train)

predictions = model.predict(X_test)

print("\n========== WORLDSIM DUMMY BASELINE ==========")

print("\nConfusion Matrix:")
print(confusion_matrix(
    y_test, predictions,
    labels=["healthy", "leak"]
))

print("\nClassification Report:")
print(classification_report(
    y_test, predictions,
    labels=["healthy", "leak"],
    zero_division=0
))

print(
    "\nBalanced Accuracy:",
    round(balanced_accuracy_score(y_test, predictions) * 100, 2),
    "%"
)

print("\n========== BASELINE COMPLETE ==========")
