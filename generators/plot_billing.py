from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd


def plot_spike_chart(
    csv_path: str = "data/billing.csv",
    out_path: str = "docs/spike_chart.png",
) -> None:
    df = pd.read_csv(csv_path)
    df["date"] = pd.to_datetime(df["date"])

    plt.figure(figsize=(12, 6))
    for service, group in df.groupby("service"):
        plt.plot(
            group["date"],
            group["daily_cost_usd"],
            marker="o",
            markersize=3,
            linewidth=1.6,
            label=service,
        )

    plt.axvspan(
        pd.to_datetime("2026-02-18"),
        pd.to_datetime("2026-02-22"),
        color="red",
        alpha=0.10,
        label="SCN-01 Spike Window",
    )
    plt.title("CostDetective Synthetic Cloud Billing (60-Day Window — SCN-01)")
    plt.xlabel("Date")
    plt.ylabel("Daily Cost (USD)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()

    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_file, dpi=200)
    plt.close()
    print(f"Saved chart to {out_file}")


if __name__ == "__main__":
    plot_spike_chart()