
import wntr
import pandas as pd
import numpy as np

from build_network import build_network


rng = np.random.default_rng(200)

LOCATIONS = ["J1", "J2", "J3", "J4"]

SEVERITIES = {
    "low": 0.000025,
    "medium": 0.000050,
    "high": 0.000075,
    "very_high": 0.000100
}

SAMPLES_PER_COMBINATION = 25

rows = []
scenario_number = 0

for location in LOCATIONS:
    for severity, coefficient in SEVERITIES.items():
        for sample in range(SAMPLES_PER_COMBINATION):

            scenario_number += 1
            wn = build_network()

            demand_multipliers = {}

            for junction in LOCATIONS:
                if rng.random() < 0.5:
                    multiplier = rng.uniform(0.50, 0.69)
                else:
                    multiplier = rng.uniform(1.31, 1.50)

                demand_multipliers[junction] = multiplier

                node = wn.get_node(junction)
                node.demand_timeseries_list[0].base_value *= multiplier

            wn.get_node(location).emitter_coefficient = coefficient

            sim = wntr.sim.EpanetSimulator(wn)
            results = sim.run_sim()

            pressure = results.node["pressure"].iloc[0]
            flow = results.link["flowrate"].iloc[0]

            leak_flow = (
                coefficient
                * max(pressure[location], 0) ** 0.5
                * 1000
            )

            row = {
                "scenario_id": scenario_number,
                "label": "leak",
                "leak_location": location,
                "leak_severity": severity,
                "emitter_coefficient": coefficient,
                "leak_flow_Lps": leak_flow
            }

            for junction in LOCATIONS:
                row[f"pressure_{junction}_m"] = pressure[junction]

            for pipe in ["P1", "P2", "P3", "P4", "P5"]:
                row[f"flow_{pipe}_Lps"] = flow[pipe] * 1000

            for junction, multiplier in demand_multipliers.items():
                row[f"demand_multiplier_{junction}"] = multiplier

            rows.append(row)

        print(f"Completed: {location} - {severity}")


df = pd.DataFrame(rows)

output_path = "outputs/independent_demand_test.csv"
df.to_csv(output_path, index=False)

print("\n========== INDEPENDENT TEST DATASET ==========")
print("Total scenarios:", len(df))
print("\nLeak locations:")
print(df["leak_location"].value_counts())
print("\nLeak severity:")
print(df["leak_severity"].value_counts())

print("\nDemand multiplier ranges:")
for junction in LOCATIONS:
    column = f"demand_multiplier_{junction}"
    print(
        junction,
        "Min:", round(df[column].min(), 3),
        "Max:", round(df[column].max(), 3)
    )

print("\nMissing values:", df.isnull().sum().sum())
print("Dataset shape:", df.shape)
print("Saved to:", output_path)
