
import pandas as pd
import joblib
from pathlib import Path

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

# ============================================================
# 1. LOAD DATASET
# ============================================================

df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

# Keep only leak scenarios
leaks = df[df["label"] == "leak"].copy()

# ============================================================
# 2. DEFINE FEATURES
# ============================================================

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

X = leaks[FEATURES]
y = leaks["leak_location"]

# ============================================================
# 3. DEFINE MODEL
# ============================================================

def create_model():
    return Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        ))
    ])


# ============================================================
# 4. STRATIFIED CROSS-VALIDATION
# ============================================================

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

model = create_model()

predictions = cross_val_predict(
    model,
    X,
    y,
    cv=cv
)

# ============================================================
# 5. EVALUATION
# ============================================================

print("\n========== LEAK LOCALISATION RESULTS ==========")

print(f"\nTotal leak samples: {len(leaks)}")
print(f"Input features: {len(FEATURES)}")

print("\nAccuracy:")
print(f"{accuracy_score(y, predictions):.4f}")

print("\nBalanced Accuracy:")
print(f"{balanced_accuracy_score(y, predictions):.4f}")

print("\nMacro F1 Score:")
print(f"{f1_score(y, predictions, average='macro'):.4f}")

print("\nClassification Report:")
print(classification_report(y, predictions, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(
    y,
    predictions,
    labels=["J1", "J2", "J3", "J4"]
))

# ============================================================
# 6. SAVE CROSS-VALIDATION PREDICTIONS
# ============================================================

leaks["predicted_location"] = predictions

Path("outputs").mkdir(exist_ok=True)

leaks.to_csv(
    "outputs/localisation_predictions.csv",
    index=False
)

print("\nPredictions saved to outputs/localisation_predictions.csv")

# ============================================================
# 7. TRAIN FINAL MODEL ON ALL LEAK SAMPLES
# ============================================================

print("\n========== TRAINING FINAL LOCALISATION MODEL ==========")

final_model = create_model()
final_model.fit(X, y)

# Save separately to preserve any older localisation model
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(exist_ok=True)

model_path = MODEL_DIR / "leak_localisation_demand_aware.joblib"

joblib.dump(final_model, model_path)

print(f"\nFinal model saved to: {model_path}")
print(f"Training samples: {len(X)}")
print(f"Features: {len(FEATURES)}")
print(f"Classes: {list(final_model.classes_)}")

print("\n========== LOCALISATION COMPLETE ==========")
