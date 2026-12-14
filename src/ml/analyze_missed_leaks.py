
import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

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

predictions = cross_val_predict(model, X, y, cv=cv)

df["predicted_label"] = predictions

# Isolate missed leaks
missed = df[
    (df["label"] == "leak") &
    (df["predicted_label"] == "healthy")
].copy()

print("\n========== MISSED LEAK ANALYSIS ==========")

print("\nTotal missed leaks:", len(missed))

print("\nMISSED LEAKS BY SEVERITY")
print(missed["leak_severity"].value_counts().sort_index())

print("\nMISSED LEAKS BY LOCATION")
print(missed["leak_location"].value_counts().sort_index())

print("\nMISSED LEAKS BY LOCATION AND SEVERITY")
print(pd.crosstab(
    missed["leak_location"],
    missed["leak_severity"]
))

# Save the missed scenarios for further investigation
missed.to_csv(
    "outputs/missed_leak_scenarios.csv",
    index=False
)

print("\nSaved: outputs/missed_leak_scenarios.csv")
print("\n========== ANALYSIS COMPLETE ==========")
