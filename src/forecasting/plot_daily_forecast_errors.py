import pandas as pd
import matplotlib.pyplot as plt

# Load daily error report
df = pd.read_csv(
    "outputs/forecasting/daily_forecast_errors.csv"
)

df["date"] = pd.to_datetime(df["date"])

# Convert errors from m3/s to L/s
df["MAE_Lps"] = df["MAE_m3s"] * 1000
df["RMSE_Lps"] = df["RMSE_m3s"] * 1000

# Plot daily forecasting errors
plt.figure(figsize=(12, 6))

plt.plot(
    df["date"],
    df["MAE_Lps"],
    marker="o",
    linewidth=2,
    label="Daily MAE"
)

plt.plot(
    df["date"],
    df["RMSE_Lps"],
    marker="s",
    linewidth=2,
    label="Daily RMSE"
)

plt.title("Daily Recursive Forecasting Error Analysis")
plt.xlabel("Date")
plt.ylabel("Error (L/s)")
plt.legend()
plt.grid(alpha=0.3)

plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(
    "outputs/forecasting/daily_forecast_error_plot.png",
    dpi=300
)

plt.show()