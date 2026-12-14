
import numpy as np
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score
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

# Obtain out-of-fold leak probabilities
probabilities = cross_val_predict(
    model,
    X,
    y,
    cv=cv,
    method="predict_proba"
)

# The probability columns follow the classifier's class order.
# Logistic Regression classes are: healthy, leak.
leak_probabilities = probabilities[:, 1]

thresholds = [0.5, 0.4, 0.3, 0.2]

results = []

print("\n========== DETECTION THRESHOLD EXPERIMENT ==========")

for threshold in thresholds:

    predictions = np.where(
        leak_probabilities >= threshold,
        "leak",
        "healthy"
    )

    matrix = confusion_matrix(
        y,
        predictions,
        labels=["healthy", "leak"]
    )

    tn, fp, fn, tp = matrix.ravel()

    leak_rows = df["label"] == "leak"
    low_rows = df["leak_severity"] == "low"

    low_leak_rows = leak_rows & low_rows
    low_leaks_detected = (
        predictions[low_leak_rows] == "leak"
    ).sum()

    low_leak_recall = (
        low_leaks_detected / low_leak_rows.sum()
    )

    results.append({
        "threshold": threshold,
        "accuracy": accuracy_score(y, predictions),
        "balanced_accuracy": balanced_accuracy_score(y, predictions),
        "leak_precision": precision_score(
            y, predictions, pos_label="leak"
        ),
        "leak_recall": recall_score(
            y, predictions, pos_label="leak"
        ),
        "healthy_recall": tn / (tn + fp),
        "low_leak_recall": low_leak_recall,
        "false_alarms": fp,
        "missed_leaks": fn
    })

    print(f"\nTHRESHOLD: {threshold}")
    print("Confusion matrix:")
    print(matrix)
    print(f"Low-severity leak recall: {low_leak_recall:.2%}")
    print(f"False alarms: {fp}")
    print(f"Missed leaks: {fn}")

results_df = pd.DataFrame(results)

results_df.to_csv(
    "outputs/threshold_comparison.csv",
    index=False
)

print("\n========== FINAL COMPARISON ==========")
print(results_df.round(4).to_string(index=False))

print("\nSaved: outputs/threshold_comparison.csv")
