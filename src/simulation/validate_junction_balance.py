
import wntr
import pandas as pd

from build_network import build_network

# Load the scenarios we already generated
scenarios = pd.read_csv("outputs/demand_scenario_dataset.csv")

junctions = ["J1", "J2", "J3", "J4"]

validation_results = []

for _, scenario in scenarios.iterrows():

    # Build a fresh network for every scenario
    wn = build_network()

    multiplier = scenario["demand_multiplier"]

    # Apply the demand condition
    for junction in junctions:
        node = wn.get_node(junction)
        node.demand_timeseries_list[0].base_value *= multiplier

    # Apply leakage, if present
    location = scenario["leak_location"]

    if location != "none":
        wn.get_node(location).emitter_coefficient = (
            scenario["emitter_coefficient"]
        )

    # Run hydraulic simulation
    simulator = wntr.sim.EpanetSimulator(wn)
    results = simulator.run_sim()

    flow = results.link["flowrate"].iloc[0]
    demand = results.node["demand"].iloc[0]

    # Check mass balance at every junction
    for junction in junctions:

        net_inflow = 0.0

        for pipe in wn.pipe_name_list:

            link = wn.get_link(pipe)
            pipe_flow = float(flow[pipe])

            # Positive flow travels from start node to end node
            if link.end_node_name == junction:
                net_inflow += pipe_flow

            if link.start_node_name == junction:
                net_inflow -= pipe_flow

        junction_demand = float(demand[junction])

        error = net_inflow - junction_demand

        validation_results.append({
            "scenario_id": int(scenario["scenario_id"]),
            "junction": junction,
            "demand_condition": scenario["demand_condition"],
            "leak_location": location,
            "net_inflow_Lps": net_inflow * 1000,
            "junction_demand_Lps": junction_demand * 1000,
            "balance_error_Lps": error * 1000
        })

# Convert results into a DataFrame
validation = pd.DataFrame(validation_results)

validation["absolute_error_Lps"] = (
    validation["balance_error_Lps"].abs()
)

tolerance = 0.01

validation["status"] = validation["absolute_error_Lps"].apply(
    lambda error: "PASS" if error <= tolerance else "FAIL"
)

print("\n========== JUNCTION-LEVEL MASS BALANCE ==========")

print(
    validation[
        [
            "scenario_id",
            "junction",
            "net_inflow_Lps",
            "junction_demand_Lps",
            "balance_error_Lps",
            "status"
        ]
    ].round(7).to_string(index=False)
)

print("\n========== VALIDATION SUMMARY ==========")

print("Total junction checks:", len(validation))
print("Passed:", (validation["status"] == "PASS").sum())
print("Failed:", (validation["status"] == "FAIL").sum())

print(
    "Maximum absolute error:",
    validation["absolute_error_Lps"].max(),
    "L/s"
)

validation.to_csv(
    "outputs/junction_balance_validation.csv",
    index=False
)

print("\nResults saved to outputs/junction_balance_validation.csv")
