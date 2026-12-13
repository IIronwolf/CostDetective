import boto3
import json
from moto import mock_aws
@mock_aws
def probe_cost_explorer():
    # Create a simulated AWS Cost Explorer client.
    ce = boto3.client("ce", region_name="us-east-1")
    # Request daily costs grouped by AWS service.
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
    # Save the raw response so we can inspect its structure.
    output_path = "experiments/raw_ce_response.json"
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(response, file, indent=2, default=str)
    print(f"Cost Explorer response saved to {output_path}")
    print(json.dumps(response, indent=2, default=str))
if __name__ == "__main__":
    probe_cost_explorer()