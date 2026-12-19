
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

# Load simulation dataset
df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

# Keep only leak scenarios
leaks = df[df["label"] == "leak"].copy()

# Sensor measurements and demand context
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

# Inputs and target
X = leaks[FEATURES]
y = leaks["leak_location"]

# Five-fold stratified cross-validation
cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

# Logistic Regression pipeline
model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ))
])

# Generate out-of-fold predictions
predictions = cross_val_predict(
    model,
    X,
    y,
    cv=cv
)

# Evaluation
print("\n========== LEAK LOCALISATION RESULTS ==========")

print("\nAccuracy:")
print(f"{accuracy_score(y, predictions):.4f}")

print("\nBalanced Accuracy:")
print(f"{balanced_accuracy_score(y, predictions):.4f}")

print("\nMacro F1 Score:")
print(f"{f1_score(y, predictions, average='macro'):.4f}")

print("\nClassification Report:")
print(classification_report(y, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(
    y,
    predictions,
    labels=["J1", "J2", "J3", "J4"]
))

# Save predictions for further analysis
leaks["predicted_location"] = predictions

leaks.to_csv(
    "outputs/localisation_predictions.csv",
    index=False
)

print("\nPredictions saved to outputs/localisation_predictions.csv")

print("\n========== LOCALISATION COMPLETE ==========")
