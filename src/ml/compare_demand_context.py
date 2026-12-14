
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    balanced_accuracy_score,
    classification_report
)

df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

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

y = df["label"]

# Identical train/test split for both experiments
train_idx, test_idx = train_test_split(
    df.index,
    test_size=0.20,
    random_state=42,
    stratify=y
)

experiments = {
    "Sensor only": SENSOR_FEATURES,
    "Sensor + demand context": SENSOR_FEATURES + DEMAND_FEATURES
}

print("\n========== DEMAND CONTEXT EXPERIMENT ==========")

for name, features in experiments.items():

    X_train = df.loc[train_idx, features]
    X_test = df.loc[test_idx, features]

    y_train = y.loc[train_idx]
    y_test = y.loc[test_idx]

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)
    predictions = model.predict(X_test)

    score = balanced_accuracy_score(y_test, predictions)

    print(f"\n========== {name} ==========")
    print(f"Number of features: {len(features)}")
    print(f"Balanced accuracy: {score * 100:.2f}%")

    print("\nClassification report:")
    print(classification_report(
        y_test,
        predictions,
        labels=["healthy", "leak"],
        zero_division=0
    ))

print("\n========== EXPERIMENT COMPLETE ==========")
