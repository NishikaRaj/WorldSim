
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    classification_report
)

df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

# Only leak scenarios
leaks = df[df["label"] == "leak"].copy()

SENSOR_FEATURES = [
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

DEMAND_FEATURES = [
    "demand_multiplier_J1",
    "demand_multiplier_J2",
    "demand_multiplier_J3",
    "demand_multiplier_J4"
]

y = leaks["leak_location"]

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42
    ))
])

experiments = {
    "Sensor Only": SENSOR_FEATURES,
    "Sensor + Demand Context": SENSOR_FEATURES + DEMAND_FEATURES
}

results = []

for name, features in experiments.items():

    X = leaks[features]

    predictions = cross_val_predict(
        model,
        X,
        y,
        cv=cv
    )

    accuracy = accuracy_score(y, predictions)
    balanced_accuracy = balanced_accuracy_score(y, predictions)
    macro_f1 = f1_score(y, predictions, average="macro")

    results.append({
        "Model": name,
        "Features": len(features),
        "Accuracy": accuracy,
        "Balanced Accuracy": balanced_accuracy,
        "Macro F1": macro_f1
    })

    print(f"\n========== {name.upper()} ==========")
    print(classification_report(y, predictions))

results_df = pd.DataFrame(results)

results_df.to_csv(
    "outputs/localisation_feature_comparison.csv",
    index=False
)

print("\n========== FINAL COMPARISON ==========")
print(results_df.round(4).to_string(index=False))

print("\nSaved: outputs/localisation_feature_comparison.csv")
