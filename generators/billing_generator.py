"""Deterministic AWS billing CSV generator for Week 2 (clean + SCN-01..SCN-05)."""

from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
START_DATE = date(2026, 2, 1)
NUM_DAYS = 60  # 2026-02-01 through 2026-04-01 inclusive (2026 is not a leap year)
SEED = 42
CURRENCY = "USD"
ENV_TAG = "prod-us-east-1"

FIELDNAMES = [
    "date",
    "service",
    "usage_type",
    "daily_cost_usd",
    "currency",
    "env_tag",
]

# service -> (usage_type, weekday_mean, weekend_multiplier, noise_half_range)
SERVICE_CONFIG: dict[str, tuple[str, float, float, float]] = {
    "EC2": ("BoxUsage:m6i.large", 120.0, 0.85, 0.08),
    "Lambda": ("AWS-Lambda-GB-Second", 15.0, 0.75, 0.12),
    "NAT Gateway": ("NatGateway-Bytes", 25.0, 0.80, 0.10),
    "RDS": ("InstanceUsage:db.r6g.large", 75.0, 0.95, 0.05),
    "S3": ("TimedStorage-ByteHrs", 40.0, 1.00, 0.03),
}

SCENARIOS: dict[str, dict | None] = {
    "clean": None,
    "scn_01": {
        # Autoscaling cap left at 8: EC2 near $310/day (overrides weekend reduction)
        "type": "fixed",
        "services": ("EC2",),
        "start": date(2026, 2, 18),
        "end": date(2026, 2, 22),
        "target_cost": 310.0,
    },
    "scn_02": {
        # Forgotten GPU instance: EC2 near $460/day (overrides weekend reduction)
        "type": "fixed",
        "services": ("EC2",),
        "start": date(2026, 2, 25),
        "end": date(2026, 3, 2),
        "target_cost": 460.0,
    },
    "scn_03": {
        # Image-pull transfer surge: NAT Gateway near $190/day (overrides weekend reduction)
        "type": "fixed",
        "services": ("NAT Gateway",),
        "start": date(2026, 3, 3),
        "end": date(2026, 3, 5),
        "target_cost": 190.0,
    },
    "scn_04": {
        # Lifecycle policy removed: S3 increases ~$12/day from its baseline
        "type": "ramp",
        "services": ("S3",),
        "start": date(2026, 3, 7),
        "end": date(2026, 3, 14),
        "daily_increment": 12.0,
    },
    "scn_05": {
        # Legitimate launch surge: EC2 and RDS both increase 85%
        "type": "multiplier",
        "services": ("EC2", "RDS"),
        "start": date(2026, 3, 11),
        "end": date(2026, 3, 13),
        "multiplier": 1.85,
    },
}


def generate_billing_rows(scenario_name: str, seed: int = SEED) -> list[dict]:
    """Generate 300 deterministic billing rows sorted ascending by (date, service)."""
    if scenario_name not in SCENARIOS:
        raise ValueError(f"Unknown scenario: {scenario_name}")

    rng = random.Random(seed)
    cfg = SCENARIOS[scenario_name]
    rows: list[dict] = []

    for day_offset in range(NUM_DAYS):
        current_date = START_DATE + timedelta(days=day_offset)
        is_weekend = current_date.weekday() >= 5

        for service in sorted(SERVICE_CONFIG.keys()):
            usage_type, weekday_mean, weekend_mult, noise_range = SERVICE_CONFIG[service]
            # 3-sigma Gaussian clamped to +/-noise_range keeps values inside Scenario Bible
            # bounds and avoids the uniform-draw Lambda false spike (z=3.04) on seed=42.
            noise = max(-noise_range, min(noise_range, rng.gauss(0.0, noise_range / 3.0)))
            baseline = weekday_mean * (weekend_mult if is_weekend else 1.0)

            in_incident = (
                cfg is not None
                and cfg["start"] <= current_date <= cfg["end"]
                and service in cfg["services"]
            )

            if in_incident:
                scn_type = cfg["type"]
                if scn_type == "fixed":
                    # Fixed-value incident targets override weekend reduction
                    cost = cfg["target_cost"] * (1.0 + noise)
                elif scn_type == "ramp":
                    days_in = (current_date - cfg["start"]).days + 1
                    cost = (baseline + cfg["daily_increment"] * days_in) * (1.0 + noise)
                elif scn_type == "multiplier":
                    cost = baseline * cfg["multiplier"] * (1.0 + noise)
                else:
                    raise ValueError(f"Unsupported scenario type: {scn_type}")
            else:
                cost = baseline * (1.0 + noise)

            rows.append(
                {
                    "date": current_date.isoformat(),
                    "service": service,
                    "usage_type": usage_type,
                    "daily_cost_usd": max(0.0, round(cost, 2)),
                    "currency": CURRENCY,
                    "env_tag": ENV_TAG,
                }
            )

    return rows


def write_csv(rows: list[dict], out_path: Path) -> None:
    """Write rows in UTF-8 with two-decimal cost formatting and clean newlines."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    **row,
                    "daily_cost_usd": f"{row['daily_cost_usd']:.2f}",
                }
            )


def generate_all(output_dir: Path = REPO_ROOT / "data", seed: int = SEED) -> None:
    """Generate billing_clean.csv and billing_scn_01.csv through billing_scn_05.csv."""
    for name in SCENARIOS:
        rows = generate_billing_rows(name, seed=seed)
        out_path = output_dir / f"billing_{name}.csv"
        write_csv(rows, out_path)
        print(f"Wrote {out_path} ({len(rows)} rows)")


if __name__ == "__main__":
    generate_all()