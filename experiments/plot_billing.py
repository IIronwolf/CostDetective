
import pandas as pd
import matplotlib.pyplot as plt

# Load the generated billing data.
df = pd.read_csv("data/billing.csv")

# Convert date strings into actual dates for plotting.
df["date"] = pd.to_datetime(df["date"])

# Create the chart.
plt.figure(figsize=(14, 7))

for service in df["service"].unique():
    service_data = df[df["service"] == service]

    plt.plot(
        service_data["date"],
        service_data["daily_cost_usd"],
        label=service,
        linewidth=1.8,
    )

# Highlight the SCN-01 anomaly window.
plt.axvspan(
    pd.Timestamp("2026-02-18"),
    pd.Timestamp("2026-02-22"),
    alpha=0.15,
    label="EC2 anomaly window",
)

plt.title("Daily Cloud Cost by Service — SCN-01")
plt.xlabel("Date")
plt.ylabel("Daily Cost (USD)")
plt.legend()
plt.grid(True, alpha=0.3)
plt.xticks(rotation=45)
plt.tight_layout()

# Save a high-resolution chart.
plt.savefig("docs/spike_chart.png", dpi=300, bbox_inches="tight")
plt.close()

print("Chart saved to docs/spike_chart.png")
