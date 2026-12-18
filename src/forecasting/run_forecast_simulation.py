
import pandas as pd
import wntr

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.simulation.build_network import build_network


# Load 24-hour forecast
forecast = pd.read_csv(
    "outputs/forecasting/next_24_hours.csv"
)

# Base junction demands from our network
base_demands = {
    "J1": 0.005,
    "J2": 0.004,
    "J3": 0.006,
    "J4": 0.003
}

base_total = sum(base_demands.values())

results = []

for _, row in forecast.iterrows():

    predicted_total = row["predicted_demand_m3s"]

    # Calculate demand scaling factor
    multiplier = predicted_total / base_total

    # Create a fresh network
    wn = build_network()

    # Apply forecasted demand to each junction
    for junction, base_demand in base_demands.items():

        node = wn.get_node(junction)

        node.demand_timeseries_list[0].base_value = (
            base_demand * multiplier
        )

    # Run hydraulic simulation
    sim = wntr.sim.EpanetSimulator(wn)
    simulation_results = sim.run_sim()

    # Extract pressure and flow results
    pressure = simulation_results.node["pressure"].iloc[0]
    flow = simulation_results.link["flowrate"].iloc[0]

    result = {
        "timestamp": row["timestamp"],
        "predicted_total_demand_m3s": predicted_total,
        "demand_multiplier": multiplier
    }

    for junction in base_demands:
        result[f"pressure_{junction}_m"] = pressure[junction]

    for pipe in ["P1", "P2", "P3", "P4", "P5"]:
        result[f"flow_{pipe}_m3s"] = flow[pipe]

    results.append(result)


# Save simulation results
results_df = pd.DataFrame(results)

results_df.to_csv(
    "outputs/forecasting/forecast_hydraulic_results.csv",
    index=False
)

print("========== FORECAST-DRIVEN HYDRAULIC SIMULATION ==========")

print("\nFirst five simulation results:")
print(results_df.head().to_string(index=False))

print("\nTotal simulated hours:", len(results_df))

print("\nAverage junction pressures:")
for junction in base_demands:
    print(
        junction,
        round(results_df[f"pressure_{junction}_m"].mean(), 3),
        "m"
    )

print("\nResults saved successfully.")
