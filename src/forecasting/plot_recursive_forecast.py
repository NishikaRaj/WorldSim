import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(
    "outputs/forecasting/recursive_forecast_evaluation.csv"
)

df["timestamp"] = pd.to_datetime(df["timestamp"])

plt.figure(figsize=(15, 6))

plt.plot(
    df["timestamp"],
    df["actual_demand_m3s"] * 1000,
    label="Actual Demand",
    linewidth=2
)

plt.plot(
    df["timestamp"],
    df["predicted_demand_m3s"] * 1000,
    label="Recursive Forecast",
    linestyle="--"
)

plt.title("7-Day Recursive Water Demand Forecast")
plt.xlabel("Time")
plt.ylabel("Water Demand (L/s)")
plt.legend()
plt.grid(alpha=0.3)

plt.tight_layout()

plt.savefig(
    "outputs/forecasting/recursive_forecast_plot.png",
    dpi=300
)

plt.show()