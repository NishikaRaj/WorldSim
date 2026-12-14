
import pandas as pd

df = pd.read_csv("outputs/ml_dataset.csv")

FEATURES = [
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

print("\n========== SENSOR FEATURE ANALYSIS ==========")

for feature in FEATURES:

    healthy = df.loc[
        df["label"] == "healthy", feature
    ]

    leak = df.loc[
        df["label"] == "leak", feature
    ]

    print(f"\n{feature}")

    print(
        f"Healthy: mean={healthy.mean():.4f}, "
        f"std={healthy.std():.4f}"
    )

    print(
        f"Leak:    mean={leak.mean():.4f}, "
        f"std={leak.std():.4f}"
    )

    difference = leak.mean() - healthy.mean()

    print(f"Mean difference: {difference:.4f}")

print("\n========== ANALYSIS COMPLETE ==========")
