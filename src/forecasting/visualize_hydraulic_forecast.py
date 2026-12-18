
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "outputs/forecasting/forecast_hydraulic_results.csv"
)

df["timestamp"] = pd.to_datetime(df["timestamp"])

fig, axes = plt.subplots(2, 1, figsize=(14, 9), sharex=True)

# Total demand
axes[0].plot(
    df["timestamp"],
    df["predicted_total_demand_m3s"] * 1000,
    marker="o",
    label="Predicted Demand"
)

axes[0].set_title("Forecasted Water Demand")
axes[0].set_ylabel("Demand (L/s)")
axes[0].legend()
axes[0].grid(alpha=0.3)

# Junction pressures
for junction in ["J1", "J2", "J3", "J4"]:
    axes[1].plot(
        df["timestamp"],
        df[f"pressure_{junction}_m"],
        marker=".",
        label=junction
    )

axes[1].set_title("Hydraulic Pressure Under Forecasted Demand")
axes[1].set_ylabel("Pressure (m)")
axes[1].set_xlabel("Time")
axes[1].legend()
axes[1].grid(alpha=0.3)

plt.tight_layout()

plt.savefig(
    "outputs/forecasting/hydraulic_forecast_analysis.png",
    dpi=300
)

plt.show()
