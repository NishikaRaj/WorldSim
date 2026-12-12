
import numpy as np
import pandas as pd
import wntr

from build_network import build_network


# Load randomized dataset
df = pd.read_csv("outputs/randomized_scenario_dataset.csv")

JUNCTIONS = ["J1", "J2", "J3", "J4"]
TOLERANCE = 0.01  # L/s

global_results = []
junction_results = []

for _, scenario in df.iterrows():

    wn = build_network()

    # Reconstruct the exact demand conditions
    for junction in JUNCTIONS:
        multiplier = scenario[f"demand_multiplier_{junction}"]
        node = wn.get_node(junction)
        node.demand_timeseries_list[0].base_value = (
            node.base_demand * multiplier
        )

    # Reconstruct the leak condition
    if scenario["leak_location"] != "none":
        wn.get_node(
            scenario["leak_location"]
        ).emitter_coefficient = scenario["emitter_coefficient"]

    # Run hydraulic simulation
    simulator = wntr.sim.EpanetSimulator(wn)
    results = simulator.run_sim()

    flow = results.link["flowrate"].iloc[0]
    demand = results.node["demand"].iloc[0]

    # --------------------------------
    # GLOBAL MASS BALANCE
    # --------------------------------

    inflow = float(flow["P1"]) * 1000
    total_demand = float(demand.loc[JUNCTIONS].sum()) * 1000

    global_error = inflow - total_demand

    global_results.append({
        "scenario_id": int(scenario["scenario_id"]),
        "inflow_Lps": inflow,
        "total_demand_Lps": total_demand,
        "balance_error_Lps": global_error,
        "status": "PASS" if abs(global_error) <= TOLERANCE else "FAIL"
    })

    # --------------------------------
    # JUNCTION-LEVEL MASS BALANCE
    # --------------------------------

    for junction in JUNCTIONS:

        net_inflow = 0.0

        for pipe in wn.pipe_name_list:

            link = wn.get_link(pipe)
            pipe_flow = float(flow[pipe])

            if link.end_node_name == junction:
                net_inflow += pipe_flow

            if link.start_node_name == junction:
                net_inflow -= pipe_flow

        junction_demand = float(demand[junction])

        error = (net_inflow - junction_demand) * 1000

        junction_results.append({
            "scenario_id": int(scenario["scenario_id"]),
            "junction": junction,
            "balance_error_Lps": error,
            "status": "PASS" if abs(error) <= TOLERANCE else "FAIL"
        })


# Convert results to DataFrames
global_df = pd.DataFrame(global_results)
junction_df = pd.DataFrame(junction_results)

# Check dataset numeric values
numeric_df = df.select_dtypes(include="number")

finite_values = np.isfinite(numeric_df.to_numpy()).all()
missing_values = int(df.isnull().sum().sum())

# Save validation reports
global_df.to_csv(
    "outputs/randomized_global_validation.csv",
    index=False
)

junction_df.to_csv(
    "outputs/randomized_junction_validation.csv",
    index=False
)


# --------------------------------
# VALIDATION SUMMARY
# --------------------------------

print("\n========== RANDOMIZED DATASET VALIDATION ==========")

print("\nGLOBAL MASS BALANCE")
print("Total checks:", len(global_df))
print("Passed:", (global_df["status"] == "PASS").sum())
print("Failed:", (global_df["status"] == "FAIL").sum())
print(
    "Maximum absolute error:",
    global_df["balance_error_Lps"].abs().max(),
    "L/s"
)

print("\nJUNCTION-LEVEL MASS BALANCE")
print("Total checks:", len(junction_df))
print("Passed:", (junction_df["status"] == "PASS").sum())
print("Failed:", (junction_df["status"] == "FAIL").sum())
print(
    "Maximum absolute error:",
    junction_df["balance_error_Lps"].abs().max(),
    "L/s"
)

print("\nDATA QUALITY")
print("Missing values:", missing_values)
print("All numeric values finite:", finite_values)

print("\nReports saved:")
print("outputs/randomized_global_validation.csv")
print("outputs/randomized_junction_validation.csv")

print("\n========== VALIDATION COMPLETE ==========")
