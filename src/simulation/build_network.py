
import wntr

# 1. CREATE WATER NETWORK MODEL

wn = wntr.network.WaterNetworkModel()

# 2. ADD WATER SOURCE

wn.add_reservoir(
    name="R1",
    base_head=100
)

# 3. ADD JUNCTIONS

wn.add_junction("J1", base_demand=0.005, elevation=10)
wn.add_junction("J2", base_demand=0.004, elevation=12)
wn.add_junction("J3", base_demand=0.006, elevation=15)
wn.add_junction("J4", base_demand=0.003, elevation=11)


# 4. ADD PIPES


wn.add_pipe("P1", "R1", "J1", length=500, diameter=0.3, roughness=100)
wn.add_pipe("P2", "J1", "J2", length=300, diameter=0.2, roughness=100)
wn.add_pipe("P3", "J1", "J3", length=400, diameter=0.2, roughness=100)
wn.add_pipe("P4", "J2", "J4", length=250, diameter=0.15, roughness=100)
wn.add_pipe("P5", "J3", "J4", length=350, diameter=0.15, roughness=100)

# 5. CONFIGURE SIMULATION


wn.options.time.duration = 0
wn.options.hydraulic.demand_model = "DDA"


# 6. RUN HYDRAULIC SIMULATION


sim = wntr.sim.EpanetSimulator(wn)
results = sim.run_sim()


# 7. DISPLAY RESULTS


print("\n========== WORLDSIM: NETWORK 001 ==========")

print("\nJUNCTION PRESSURES (metres):")
print(results.node["pressure"].iloc[0])

print("\nPIPE FLOWS (m³/s):")
print(results.link["flowrate"].iloc[0])



# 8. VALIDATE MASS CONSERVATION


flows = results.link["flowrate"].iloc[0]
demands = results.node["demand"].iloc[0]

incoming = {name: 0.0 for name in wn.junction_name_list}
outgoing = {name: 0.0 for name in wn.junction_name_list}

for link_name in wn.link_name_list:

    link = wn.get_link(link_name)

    start = link.start_node_name
    end = link.end_node_name

    flow = float(flows[link_name])

    if flow >= 0:
        if start in outgoing:
            outgoing[start] += flow
        if end in incoming:
            incoming[end] += flow
    else:
        if end in outgoing:
            outgoing[end] += abs(flow)
        if start in incoming:
            incoming[start] += abs(flow)

print("\nMASS CONSERVATION CHECK:")
print("--------------------------------")

for node in wn.junction_name_list:

    residual = (
        incoming[node]
        - outgoing[node]
        - float(demands[node])
    )

    print(f"{node}: Flow balance error = {residual:.8f} m3/s")

print("--------------------------------")


print("\n========== SIMULATION COMPLETE ==========")


# ==========================================
# 9. EXPERIMENT: INTRODUCE A WATER LEAK
# ==========================================

print("\n========== WORLDSIM: LEAK EXPERIMENT ==========")

# Introduce a leak at junction J3
wn.get_node("J3").emitter_coefficient = 0.0001

# Run the modified hydraulic simulation
leak_sim = wntr.sim.EpanetSimulator(wn)
leak_results = leak_sim.run_sim()

# Extract leak scenario results
leak_pressure = leak_results.node["pressure"].iloc[0]
leak_flow = leak_results.link["flowrate"].iloc[0]
leak_demand = leak_results.node["demand"].iloc[0]

print("\nPRESSURE AFTER INTRODUCING LEAK (metres):")
print(leak_pressure)

print("\nPIPE FLOWS AFTER INTRODUCING LEAK (m3/s):")
print(leak_flow)

# Sum demand only at junctions, excluding the reservoir
total_consumption = leak_demand[wn.junction_name_list].sum()

print("\nTOTAL NETWORK CONSUMPTION INCLUDING LEAKAGE:")
print(f"{total_consumption:.6f} m3/s")
print(f"{total_consumption * 1000:.3f} L/s")

# Estimate leakage at J3
normal_demand_j3 = wn.get_node("J3").base_demand

leakage = leak_demand["J3"] - normal_demand_j3

print(f"\nESTIMATED LEAKAGE AT J3: {leakage:.6f} m3/s")
print(f"ESTIMATED LEAKAGE AT J3: {leakage * 1000:.3f} L/s")

print("\n========== LEAK SIMULATION COMPLETE ==========")


# ==========================================
# 10. HEALTHY VS LEAKING NETWORK COMPARISON
# ==========================================

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

print("\n========== WORLDSIM: COMPARISON ANALYSIS ==========")

# Create output directories
output_dir = Path("outputs")
figures_dir = output_dir / "figures"

figures_dir.mkdir(parents=True, exist_ok=True)

# Select junctions and pipes
junctions = wn.junction_name_list
pipes = wn.pipe_name_list

# Extract healthy and leaking pressure values
healthy_pressure = results.node["pressure"].iloc[0][junctions]
leak_pressure = leak_results.node["pressure"].iloc[0][junctions]

# Extract healthy and leaking pipe flow values
healthy_flow = results.link["flowrate"].iloc[0][pipes]
leak_flow = leak_results.link["flowrate"].iloc[0][pipes]

# ==========================================
# PRESSURE COMPARISON
# ==========================================

pressure_comparison = pd.DataFrame({
    "Junction": junctions,
    "Healthy_Pressure": healthy_pressure.values,
    "Leak_Pressure": leak_pressure.values
})

pressure_comparison["Pressure_Change"] = (
    pressure_comparison["Leak_Pressure"]
    - pressure_comparison["Healthy_Pressure"]
)

pressure_comparison["Percentage_Change"] = (
    pressure_comparison["Pressure_Change"]
    / pressure_comparison["Healthy_Pressure"]
) * 100

pressure_comparison.to_csv(
    output_dir / "pressure_comparison.csv",
    index=False
)

# Plot pressure comparison
x = range(len(junctions))
width = 0.35

plt.figure(figsize=(9, 5))

plt.bar(
    [i - width/2 for i in x],
    healthy_pressure.values,
    width,
    label="Healthy Network"
)

plt.bar(
    [i + width/2 for i in x],
    leak_pressure.values,
    width,
    label="Leaking Network"
)

plt.xticks(list(x), junctions)
plt.xlabel("Junction")
plt.ylabel("Pressure Head (m)")
plt.title("Pressure Comparison: Healthy vs Leaking Network")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    figures_dir / "pressure_comparison.png",
    dpi=300
)

plt.close()

# ==========================================
# PIPE FLOW COMPARISON
# ==========================================

flow_comparison = pd.DataFrame({
    "Pipe": pipes,
    "Healthy_Flow": healthy_flow.values,
    "Leak_Flow": leak_flow.values
})

flow_comparison["Flow_Change"] = (
    flow_comparison["Leak_Flow"]
    - flow_comparison["Healthy_Flow"]
)

flow_comparison["Percentage_Change"] = (
    flow_comparison["Flow_Change"]
    / flow_comparison["Healthy_Flow"]
) * 100

flow_comparison.to_csv(
    output_dir / "flow_comparison.csv",
    index=False
)

# Plot flow comparison
x = range(len(pipes))

plt.figure(figsize=(9, 5))

plt.bar(
    [i - width/2 for i in x],
    healthy_flow.values * 1000,
    width,
    label="Healthy Network"
)

plt.bar(
    [i + width/2 for i in x],
    leak_flow.values * 1000,
    width,
    label="Leaking Network"
)

plt.xticks(list(x), pipes)
plt.xlabel("Pipe")
plt.ylabel("Flow Rate (L/s)")
plt.title("Pipe Flow Comparison: Healthy vs Leaking Network")
plt.legend()
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    figures_dir / "flow_comparison.png",
    dpi=300
)

plt.close()

# ==========================================
# FINAL SUMMARY
# ==========================================

print("\nPRESSURE COMPARISON:")
print(pressure_comparison.round(4).to_string(index=False))

print("\nFLOW COMPARISON:")
print(flow_comparison.round(6).to_string(index=False))

print("\nFiles saved successfully:")
print("outputs/pressure_comparison.csv")
print("outputs/flow_comparison.csv")
print("outputs/figures/pressure_comparison.png")
print("outputs/figures/flow_comparison.png")

print("\n========== ANALYSIS COMPLETE ==========")




