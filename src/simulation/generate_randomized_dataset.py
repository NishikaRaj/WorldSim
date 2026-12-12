
import random
import wntr
import pandas as pd
from pathlib import Path

from build_network import build_network


# ----------------------------------------
# CONFIGURATION
# ----------------------------------------

RANDOM_SEED = 42

NUM_HEALTHY_SCENARIOS = 100
SCENARIOS_PER_LEAK_COMBINATION = 25

JUNCTIONS = ["J1", "J2", "J3", "J4"]

BASE_DEMANDS = {
    "J1": 0.005,
    "J2": 0.004,
    "J3": 0.006,
    "J4": 0.003
}

DEMAND_RANGE = (0.7, 1.3)

LEAK_SEVERITIES = {
    "low": 0.000025,
    "medium": 0.000050,
    "high": 0.000075,
    "very_high": 0.000100
}

rng = random.Random(RANDOM_SEED)


# ----------------------------------------
# GENERATE SCENARIO DEFINITIONS
# ----------------------------------------

scenarios = []


def generate_demands():
    return {
        junction: rng.uniform(*DEMAND_RANGE)
        for junction in JUNCTIONS
    }


# Generate healthy scenarios
for _ in range(NUM_HEALTHY_SCENARIOS):

    scenarios.append({
        "location": "none",
        "severity": "none",
        "coefficient": 0.0,
        "demand_multipliers": generate_demands()
    })


# Generate leak scenarios
for location in JUNCTIONS:

    for severity, coefficient in LEAK_SEVERITIES.items():

        for _ in range(SCENARIOS_PER_LEAK_COMBINATION):

            scenarios.append({
                "location": location,
                "severity": severity,
                "coefficient": coefficient,
                "demand_multipliers": generate_demands()
            })


# Shuffle so healthy and leak cases are mixed
rng.shuffle(scenarios)


# ----------------------------------------
# RUN HYDRAULIC SIMULATIONS
# ----------------------------------------

all_results = []

for scenario_number, scenario in enumerate(scenarios, start=1):

    wn = build_network()

    multipliers = scenario["demand_multipliers"]

    # Apply independent demand multipliers
    for junction in JUNCTIONS:

        node = wn.get_node(junction)

        node.demand_timeseries_list[0].base_value = (
            BASE_DEMANDS[junction] * multipliers[junction]
        )

    # Apply leak, if present
    location = scenario["location"]

    if location != "none":

        wn.get_node(location).emitter_coefficient = (
            scenario["coefficient"]
        )

    # Run EPANET simulation
    simulator = wntr.sim.EpanetSimulator(wn)
    results = simulator.run_sim()

    pressure = results.node["pressure"].iloc[0]
    flow = results.link["flowrate"].iloc[0]
    demand = results.node["demand"].iloc[0]

    # Calculate expected customer demand
    customer_demand = sum(
        BASE_DEMANDS[j] * multipliers[j]
        for j in JUNCTIONS
    )

    # Total demand includes customer demand and emitter leakage
    total_demand = float(demand.loc[JUNCTIONS].sum())

    leak_flow = total_demand - customer_demand

    # Remove tiny numerical residuals in healthy cases
    if abs(leak_flow) < 1e-5:
        leak_flow = 0.0

    # Build scenario record
    row = {
        "scenario_id": scenario_number,
        "label": "leak" if location != "none" else "healthy",
        "leak_location": location,
        "leak_severity": scenario["severity"],
        "emitter_coefficient": scenario["coefficient"]
    }

    # Save demand multipliers
    for junction in JUNCTIONS:
        row[f"demand_multiplier_{junction}"] = multipliers[junction]

    # Save junction pressures
    for junction in JUNCTIONS:
        row[f"pressure_{junction}_m"] = float(pressure[junction])

    # Save pipe flows in litres per second
    for pipe in wn.pipe_name_list:
        row[f"flow_{pipe}_Lps"] = float(flow[pipe] * 1000)

    row["customer_demand_Lps"] = customer_demand * 1000
    row["total_demand_Lps"] = total_demand * 1000
    row["leak_flow_Lps"] = leak_flow * 1000

    all_results.append(row)

    if scenario_number % 25 == 0:
        print(
            f"Completed {scenario_number}/{len(scenarios)} scenarios"
        )


# ----------------------------------------
# SAVE DATASET
# ----------------------------------------

dataset = pd.DataFrame(all_results)

output_path = Path("outputs/randomized_scenario_dataset.csv")
output_path.parent.mkdir(parents=True, exist_ok=True)

dataset.to_csv(output_path, index=False)


# ----------------------------------------
# DATASET SUMMARY
# ----------------------------------------

print("\n========== RANDOMIZED WORLDSIM DATASET ==========")

print("\nDataset shape:", dataset.shape)

print("\nHealthy vs leak scenarios:")
print(dataset["label"].value_counts())

print("\nLeak location distribution:")
print(dataset[dataset["label"] == "leak"]["leak_location"].value_counts())

print("\nLeak severity distribution:")
print(dataset[dataset["label"] == "leak"]["leak_severity"].value_counts())

print("\nDemand multiplier ranges:")

for junction in JUNCTIONS:
    column = f"demand_multiplier_{junction}"
    print(
        junction,
        "Min:", round(dataset[column].min(), 3),
        "Max:", round(dataset[column].max(), 3)
    )

print("\nAverage leakage by severity:")
print(
    dataset[dataset["label"] == "leak"]
    .groupby("leak_severity")["leak_flow_Lps"]
    .mean()
    .round(4)
)

print("\nMissing values:", dataset.isnull().sum().sum())

print("\nDataset saved to:", output_path)

print("\n========== GENERATION COMPLETE ==========")
