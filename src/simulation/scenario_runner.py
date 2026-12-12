
import wntr
import pandas as pd
from pathlib import Path

from build_network import build_network


# ==========================================
# 1. DEFINE OPERATING CONDITIONS
# ==========================================

demand_conditions = {
    "low": 0.7,
    "normal": 1.0,
    "high": 1.3
}

leak_severities = {
    "low": 0.00005,
    "high": 0.0001
}

junctions = ["J1", "J2", "J3", "J4"]


# ==========================================
# 2. GENERATE SCENARIO DEFINITIONS
# ==========================================

scenarios = []

for demand_name, multiplier in demand_conditions.items():

    # Healthy network under this demand condition
    scenarios.append({
        "demand_condition": demand_name,
        "demand_multiplier": multiplier,
        "location": None,
        "severity": "none",
        "coefficient": 0.0
    })

    # Leak scenarios under this demand condition
    for junction in junctions:

        for severity, coefficient in leak_severities.items():

            scenarios.append({
                "demand_condition": demand_name,
                "demand_multiplier": multiplier,
                "location": junction,
                "severity": severity,
                "coefficient": coefficient
            })


# ==========================================
# 3. RUN HYDRAULIC EXPERIMENTS
# ==========================================

all_results = []

for scenario_number, scenario in enumerate(scenarios, start=1):

    print(
        f"\nRunning scenario {scenario_number}/{len(scenarios)}"
    )

    # Always create a fresh network
    wn = build_network()

    multiplier = scenario["demand_multiplier"]

    # Change customer demand at every junction
    for junction in junctions:

        node = wn.get_node(junction)

        node.demand_timeseries_list[0].base_value *= multiplier

    # Introduce a leak if required
    if scenario["location"] is not None:

        wn.get_node(
            scenario["location"]
        ).emitter_coefficient = scenario["coefficient"]

    # Run simulation
    sim = wntr.sim.EpanetSimulator(wn)
    results = sim.run_sim()

    # Extract hydraulic measurements
    pressure = results.node["pressure"].iloc[0]
    flow = results.link["flowrate"].iloc[0]
    demand = results.node["demand"].iloc[0]

    # Expected customer demand, excluding leakage
    expected_customer_demand = sum(
        wn.get_node(j).base_demand
        for j in junctions
    )

    # Actual simulated junction demand, including leakage
    total_demand = demand[junctions].sum()

    # Estimate additional water consumed by the emitter
    leak_flow = total_demand - expected_customer_demand

    # Build dataset row
    row = {
        "scenario_id": scenario_number,
        "demand_condition": scenario["demand_condition"],
        "demand_multiplier": multiplier,
        "leak_location": scenario["location"] or "none",
        "leak_severity": scenario["severity"],
        "emitter_coefficient": scenario["coefficient"],
        "label": (
            "leak"
            if scenario["location"] is not None
            else "healthy"
        )
    }

    # Junction pressures
    for junction in junctions:
        row[f"pressure_{junction}_m"] = float(
            pressure[junction]
        )

    # Pipe flows in litres per second
    for pipe in wn.pipe_name_list:
        row[f"flow_{pipe}_Lps"] = float(
            flow[pipe] * 1000
        )

    row["customer_demand_Lps"] = (
        expected_customer_demand * 1000
    )

    row["total_demand_Lps"] = float(total_demand) * 1000

    row["leak_flow_Lps"] = float(leak_flow) * 1000

    all_results.append(row)

    print(
        f"Demand: {scenario['demand_condition']} | "
        f"Location: {row['leak_location']} | "
        f"Severity: {row['leak_severity']} | "
        f"Leak flow: {row['leak_flow_Lps']:.3f} L/s"
    )


# ==========================================
# 4. CREATE AND SAVE DATASET
# ==========================================

dataset = pd.DataFrame(all_results)

output_path = Path(
    "outputs/demand_scenario_dataset.csv"
)

output_path.parent.mkdir(parents=True, exist_ok=True)

dataset.to_csv(output_path, index=False)


# ==========================================
# 5. DISPLAY EXPERIMENT SUMMARY
# ==========================================

print("\n========== WORLDSIM DEMAND EXPERIMENT SUMMARY ==========")

print("\nDataset shape:", dataset.shape)

print("\nDemand condition distribution:")
print(dataset["demand_condition"].value_counts())

print("\nHealthy vs leak scenarios:")
print(dataset["label"].value_counts())

print("\nAverage customer demand and leakage:")
print(
    dataset.groupby(
        ["demand_condition", "label"]
    )[["customer_demand_Lps", "total_demand_Lps", "leak_flow_Lps"]]
    .mean()
    .round(4)
)

print("\nDataset saved to:", output_path)

print("\n========== EXPERIMENTS COMPLETE ==========")
