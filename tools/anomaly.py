
"""Rolling statistical anomaly detection for billing data."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd


def detect_anomalies(
    df: pd.DataFrame,
    window: int = 7,
    threshold: float = 3.0,
) -> list[dict]:
    """Detect positive billing anomalies using a per-service rolling baseline.

    Each observation is compared with the previous `window` observations
    for the same service. The current observation is excluded from its
    baseline.
    """
    if window <= 0:
        raise ValueError("window must be greater than zero")

    if not math.isfinite(threshold) or threshold < 0:
        raise ValueError("threshold must be finite and non-negative")

    required = {"date", "service", "daily_cost_usd"}
    if df.empty or not required.issubset(df.columns):
        return []

    data = df.copy()
    data["_date"] = pd.to_datetime(data["date"], errors="coerce")
    data["_cost"] = pd.to_numeric(
        data["daily_cost_usd"], errors="coerce"
    )

    data = data.dropna(subset=["_date", "service"])
    data = data.sort_values(["_date", "service"], kind="stable")

    anomalies = []

    for service, group in data.groupby("service", sort=True):
        group = group.reset_index(drop=True)
        costs = group["_cost"].to_numpy(dtype=float)

        for index in range(window, len(group)):
            history = costs[index - window:index]
            actual = costs[index]

            # Invalid values must not produce misleading statistics.
            if not np.isfinite(history).all() or not np.isfinite(actual):
                continue

            baseline = float(np.mean(history))
            std_dev = float(np.std(history, ddof=0))

            # A zero-variance baseline cannot establish a statistical spike.
            if std_dev == 0.0 or not math.isfinite(std_dev):
                continue

            z_score = (actual - baseline) / std_dev

            if not math.isfinite(z_score) or z_score < threshold:
                continue

            pct_change = (
                (actual - baseline) / baseline * 100.0
                if baseline != 0.0
                else 0.0
            )

            if not all(
                math.isfinite(value)
                for value in (baseline, actual, pct_change, z_score)
            ):
                continue

            date_value = group.iloc[index]["_date"].date().isoformat()

            anomalies.append(
                {
                    "date": date_value,
                    "service": str(service),
                    "baseline_cost_usd": float(baseline),
                    "actual_cost_usd": float(actual),
                    "pct_change": float(pct_change),
                    "z_score": float(z_score),
                    "summary": (
                        f"{service} cost increased to ${actual:.2f}, "
                        f"above its ${baseline:.2f} rolling baseline "
                        f"(z-score: {z_score:.2f})."
                    ),
                }
            )

    return sorted(
        anomalies,
        key=lambda item: (item["date"], item["service"]),
    )
