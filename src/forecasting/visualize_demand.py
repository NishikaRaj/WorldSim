
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("outputs/forecasting/synthetic_demand.csv")

df["timestamp"] = pd.to_datetime(df["timestamp"])

plt.figure(figsize=(14, 6))

plt.plot(
    df["timestamp"],
    df["total_demand_m3s"],
    label="Total Water Demand"
)

plt.title("Hourly Water Demand Across the Network")
plt.xlabel("Date")
plt.ylabel("Water Demand (m³/s)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig("outputs/forecasting/demand_timeseries.png", dpi=300)

plt.show()
