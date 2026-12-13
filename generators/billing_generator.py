import csv
import random
from pathlib import Path
from datetime import date, timedelta


# Default simulation settings
DEFAULT_START_DATE = "2026-02-01"
DEFAULT_NUM_DAYS = 60
DEFAULT_SEED = 42
DEFAULT_ENV_TAG = "prod-us-east-1"
DEFAULT_CURRENCY = "USD"


# Service cost configuration
SERVICE_CONFIG = {
    "EC2": {
        "usage_type": "BoxUsage:m6i.large",
        "weekday_mean": 120.00,
        "weekend_multiplier": 0.85,
        "noise": 0.08,
    },
    "RDS": {
        "usage_type": "InstanceUsage:db.r6g.large",
        "weekday_mean": 75.00,
        "weekend_multiplier": 0.95,
        "noise": 0.05,
    },
    "S3": {
        "usage_type": "TimedStorage-ByteHrs",
        "weekday_mean": 40.00,
        "weekend_multiplier": 1.00,
        "noise": 0.03,
    },
    "NAT Gateway": {
        "usage_type": "NatGateway-Bytes",
        "weekday_mean": 25.00,
        "weekend_multiplier": 0.80,
        "noise": 0.10,
    },
    "Lambda": {
        "usage_type": "AWS-Lambda-GB-Second",
        "weekday_mean": 15.00,
        "weekend_multiplier": 0.75,
        "noise": 0.12,
    },
}

def generate_dates(start_date: str, num_days: int) -> list[date]:
    """Generate consecutive calendar dates."""
    first_day = date.fromisoformat(start_date)

    return [
        first_day + timedelta(days=day)
        for day in range(num_days)
    ]


def calculate_daily_cost(
    service_config: dict,
    current_date: date,
    rng: random.Random,
) -> float:
    """Calculate a service's daily cost with weekend adjustment and noise."""

    baseline = service_config["weekday_mean"]

    # Saturday = 5, Sunday = 6
    if current_date.weekday() >= 5:
        baseline *= service_config["weekend_multiplier"]

    noise = service_config["noise"]

    # Apply random variation around the baseline.
    variation = rng.uniform(1 - noise, 1 + noise)

    daily_cost = baseline * variation

    return round(daily_cost, 2)


def apply_scenario_adjustment(
    daily_cost: float,
    service: str,
    current_date: date,
    scenario_id: str,
) -> float:
    if scenario_id == "SCN-01":
        spike_start = date(2026, 2, 18)
        spike_end = date(2026, 2, 22)

        if service == "EC2" and spike_start <= current_date <= spike_end:
            weekend_multiplier = SERVICE_CONFIG["EC2"]["weekend_multiplier"]

            if current_date.weekday() >= 5:
                daily_cost *= 310 / (120 * weekend_multiplier)
            else:
                daily_cost *= 310 / 120

    return round(daily_cost, 2)


def validate_generator_inputs(
    scenario_id: str,
    start_date: str,
    num_days: int,
    seed: int,
) -> None:
    """Validate inputs before generating billing records."""

    if scenario_id != "SCN-01":
        raise ValueError(
            f"Unsupported scenario: {scenario_id}. "
            "Currently supported: SCN-01"
        )

    try:
        date.fromisoformat(start_date)
    except ValueError as exc:
        raise ValueError(
            "start_date must use YYYY-MM-DD format"
        ) from exc

    if num_days <= 0:
        raise ValueError("num_days must be greater than zero")

    if type(seed) is not int:
        raise TypeError("seed must be an integer")

def generate_billing_data(
    scenario_id: str = "SCN-01",
    start_date: str = DEFAULT_START_DATE,
    num_days: int = DEFAULT_NUM_DAYS,
    seed: int = DEFAULT_SEED,
    output_path: str = "data/billing.csv",
) -> list[dict]:
    """Generate deterministic synthetic billing data."""
    validate_generator_inputs(scenario_id, start_date, num_days, seed)
    rng = random.Random(seed)
    dates = generate_dates(start_date, num_days)

    records = []

    for current_date in dates:
        for service, config in SERVICE_CONFIG.items():

            # Calculate normal daily cost.
            daily_cost = calculate_daily_cost(
                config,
                current_date,
                rng,
            )

            # Apply the selected scenario.
            daily_cost = apply_scenario_adjustment(
                daily_cost,
                service,
                current_date,
                scenario_id,
            )

            # Build one billing record.
            record = {
                "date": current_date.isoformat(),
                "service": service,
                "usage_type": config["usage_type"],
                "daily_cost_usd": daily_cost,
                "currency": DEFAULT_CURRENCY,
                "env_tag": DEFAULT_ENV_TAG,
            }

            records.append(record)

    # Sort by date, then service as required by the data contract.
    records.sort(key=lambda row: (row["date"], row["service"]))

    # Write records to CSV.
    fieldnames = [
        "date",
        "service",
        "usage_type",
        "daily_cost_usd",
        "currency",
        "env_tag",
    ]

    output_file = Path(output_path)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with output_file.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    return records

if __name__ == "__main__":
    generated_records = generate_billing_data()

    print("Billing data generated successfully!")
    print(f"Total records: {len(generated_records)}")
    print(f"Output file: data/billing.csv")
    print("\nFirst 5 records:")

    for record in generated_records[:5]:
        print(record)
