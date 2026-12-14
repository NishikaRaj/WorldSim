
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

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

experiments = {
    "Sensor only": SENSOR_FEATURES,
    "Sensor + demand context": SENSOR_FEATURES + DEMAND_FEATURES
}

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scoring = {
    "accuracy": "accuracy",
    "balanced_accuracy": "balanced_accuracy",
    "f1_macro": "f1_macro"
}

print("\n========== 5-FOLD CROSS-VALIDATION ==========")

for name, features in experiments.items():

    X = df[features]

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            class_weight="balanced",
            max_iter=1000,
            random_state=42
        ))
    ])

    results = cross_validate(
        model,
        X,
        y,
        cv=cv,
        scoring=scoring
    )

    print(f"\n{name}")

    for metric in scoring:
        scores = results[f"test_{metric}"] * 100

        print(
            f"{metric}: "
            f"{scores.mean():.2f}% "
            f"+/- {scores.std():.2f}%"
        )

print("\n========== VALIDATION COMPLETE ==========")
