
import pandas as pd

df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

# Keep only scenarios containing leaks
leaks = df[df["label"] == "leak"].copy()

print("\n========== LEAK LOCALISATION DATASET ==========")

print("\nTotal leak scenarios:", len(leaks))

print("\nLEAKS BY LOCATION")
print(leaks["leak_location"].value_counts().sort_index())

print("\nLEAKS BY SEVERITY")
print(leaks["leak_severity"].value_counts().sort_index())

print("\nLOCATION VS SEVERITY")
print(pd.crosstab(
    leaks["leak_location"],
    leaks["leak_severity"]
))

print("\nMISSING VALUES:")
print(leaks.isnull().sum().sum())

print("\n========== ANALYSIS COMPLETE ==========")
