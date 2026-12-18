
import pandas as pd
import matplotlib.pyplot as plt

# Load predictions
df = pd.read_csv("outputs/forecasting/predictions.csv")

# Display the first 7 days of test predictions
df = df.head(168)

plt.figure(figsize=(14, 6))

plt.plot(
    df["actual_demand"],
    label="Actual Demand",
    linewidth=2
)

plt.plot(
    df["random_forest_prediction"],
    label="Random Forest Forecast",
    linestyle="--"
)

plt.title("Actual vs Predicted Water Demand")
plt.xlabel("Test Hour")
plt.ylabel("Water Demand (m³/s)")

plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    "outputs/forecasting/forecast_comparison.png",
    dpi=300
)

plt.show()
