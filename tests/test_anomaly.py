
"""Unit tests for the billing anomaly detector."""

from pathlib import Path

import pandas as pd
import pytest

from tools.anomaly import detect_anomalies


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


@pytest.fixture
def billing_data():
    return pd.DataFrame(
        {
            "date": pd.date_range("2026-02-01", periods=10).strftime("%Y-%m-%d"),
            "service": ["EC2"] * 10,
            "usage_type": ["BoxUsage:m6i.large"] * 10,
            "daily_cost_usd": [
                98.0, 100.0, 102.0, 99.0, 101.0,
                100.0, 99.0, 200.0, 100.0, 100.0
            ],
            "currency": ["USD"] * 10,
            "env_tag": ["prod-us-east-1"] * 10,
        }
    )


def load_dataset(filename):
    path = DATA_DIR / filename
    assert path.exists(), f"Missing dataset: {path}"
    return pd.read_csv(path)


def test_detects_positive_spike(billing_data):
    results = detect_anomalies(billing_data)

    assert len(results) == 1
    assert results[0]["service"] == "EC2"
    assert results[0]["actual_cost_usd"] == 200.0
    assert results[0]["z_score"] >= 3.0


def test_clean_dataset_has_no_anomalies():
    results = detect_anomalies(load_dataset("billing_clean.csv"))
    assert results == []


def test_scn_01_detects_ec2_in_required_date_range():
    results = detect_anomalies(load_dataset("billing_scn_01.csv"))

    matches = [
        item for item in results
        if item["service"] == "EC2"
        and "2026-02-18" <= item["date"] <= "2026-02-22"
    ]
    assert matches


def test_scn_02_detects_ec2():
    results = detect_anomalies(load_dataset("billing_scn_02.csv"))
    assert any(item["service"] == "EC2" for item in results)


def test_scn_03_detects_nat_gateway():
    results = detect_anomalies(load_dataset("billing_scn_03.csv"))
    assert any(item["service"] == "NAT Gateway" for item in results)


def test_scn_04_detects_s3():
    results = detect_anomalies(load_dataset("billing_scn_04.csv"))
    assert any(item["service"] == "S3" for item in results)


def test_scn_05_detects_ec2_or_rds():
    results = detect_anomalies(load_dataset("billing_scn_05.csv"))
    assert any(
        item["service"] in {"EC2", "RDS"}
        for item in results
    )


def test_short_input_returns_empty_list(billing_data):
    assert detect_anomalies(billing_data.iloc[:6]) == []


def test_flat_zero_variance_returns_empty_list(billing_data):
    flat = billing_data.copy()
    flat["daily_cost_usd"] = 100.0
    assert detect_anomalies(flat) == []


def test_zero_baseline_has_finite_output():
    data = pd.DataFrame(
        {
            "date": pd.date_range("2026-02-01", periods=8),
            "service": ["EC2"] * 8,
            "daily_cost_usd": [0.0] * 7 + [10.0],
        }
    )

    results = detect_anomalies(data)

    # A zero-variance baseline must not produce a detection.
    assert results == []


def test_output_has_required_fields(billing_data):
    results = detect_anomalies(billing_data)

    required = {
        "date",
        "service",
        "baseline_cost_usd",
        "actual_cost_usd",
        "pct_change",
        "z_score",
        "summary",
    }

    for result in results:
        assert set(result) == required


def test_numeric_output_is_finite(billing_data):
    results = detect_anomalies(billing_data)

    numeric_fields = (
        "baseline_cost_usd",
        "actual_cost_usd",
        "pct_change",
        "z_score",
    )

    for result in results:
        for field in numeric_fields:
            assert isinstance(result[field], float)
            assert pd.notna(result[field])
            assert abs(result[field]) != float("inf")


def test_results_are_sorted(billing_data):
    results = detect_anomalies(billing_data)

    keys = [(item["date"], item["service"]) for item in results]
    assert keys == sorted(keys)


def test_custom_window_and_threshold(billing_data):
    results = detect_anomalies(
        billing_data,
        window=7,
        threshold=3.0,
    )
    assert results
