
import pandas as pd
from sklearn.metrics import accuracy_score

df = pd.read_csv("outputs/localisation_predictions.csv")

print("\n========== LOCALISATION BY SEVERITY ==========")

for severity in ["low", "medium", "high", "very_high"]:

    subset = df[df["leak_severity"] == severity]

    accuracy = accuracy_score(
        subset["leak_location"],
        subset["predicted_location"]
    )

    correct = (
        subset["leak_location"] ==
        subset["predicted_location"]
    ).sum()

    print(f"\nSeverity: {severity}")
    print(f"Total scenarios: {len(subset)}")
    print(f"Correct predictions: {correct}")
    print(f"Incorrect predictions: {len(subset) - correct}")
    print(f"Accuracy: {accuracy:.2%}")

print("\n========== ANALYSIS COMPLETE ==========")
