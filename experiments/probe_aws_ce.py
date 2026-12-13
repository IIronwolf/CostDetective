
import boto3
import json
import requests
from moto import mock_aws


@mock_aws
def probe_cost_explorer():
    # Prepare simulated Cost Explorer billing data.
    expected_results = {
        "results": [
            {
                "ResultsByTime": [
                    {
                        "TimePeriod": {
                            "Start": "2026-02-01",
                            "End": "2026-02-02",
                        },
                        "Total": {
                            "UnblendedCost": {
                                "Amount": "120.50",
                                "Unit": "USD",
                            }
                        },
                        "Groups": [
                            {
                                "Keys": ["EC2", "BoxUsage:m6i.large"],
                                "Metrics": {
                                    "UnblendedCost": {
                                        "Amount": "120.50",
                                        "Unit": "USD",
                                    }
                                },
                            }
                        ],
                        "Estimated": False,
                    }
                ],
                "DimensionValueAttributes": [],
            }
        ]
    }

    # Load the simulated result into Moto.
    setup_response = requests.post(
        "http://motoapi.amazonaws.com/moto-api/static/ce/cost-and-usage-results",
        json=expected_results,
    )
    setup_response.raise_for_status()

    # Create a simulated AWS Cost Explorer client.
    ce = boto3.client("ce", region_name="us-east-1")

    response = ce.get_cost_and_usage(
        TimePeriod={
            "Start": "2026-02-01",
            "End": "2026-02-05",
        },
        Granularity="DAILY",
        Metrics=["UnblendedCost"],
        GroupBy=[
            {
                "Type": "DIMENSION",
                "Key": "SERVICE",
            },
            {
                "Type": "DIMENSION",
                "Key": "USAGE_TYPE",
            },
        ],
    )

    # Verify that Moto returned populated billing data.
    results = response.get("ResultsByTime", [])

    assert results, "Cost Explorer returned no billing records."

    group = results[0]["Groups"][0]
    amount = float(group["Metrics"]["UnblendedCost"]["Amount"])

    extracted = {
        "date": results[0]["TimePeriod"]["Start"],
        "service": group["Keys"][0],
        "usage_type": group["Keys"][1],
        "daily_cost_usd": amount,
        "currency": group["Metrics"]["UnblendedCost"]["Unit"],
    }

    assert extracted["service"] == "EC2"
    assert extracted["usage_type"] == "BoxUsage:m6i.large"
    assert extracted["daily_cost_usd"] == 120.50
    assert extracted["currency"] == "USD"

    output_path = "experiments/raw_ce_response.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(response, file, indent=2, default=str)

    print("AWS Cost Explorer schema verification passed!")
    print(json.dumps(extracted, indent=2))
    print(f"Raw response saved to {output_path}")


if __name__ == "__main__":
    probe_cost_explorer()
