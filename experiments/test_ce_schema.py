
# A controlled example of an AWS Cost Explorer response.
# These values are illustrative, not real AWS billing data.

sample_response = {
    "ResultsByTime": [
        {
            "TimePeriod": {
                "Start": "2026-02-01",
                "End": "2026-02-02"
            },
            "Groups": [
                {
                    "Keys": [
                        "EC2",
                        "BoxUsage:m6i.large"
                    ],
                    "Metrics": {
                        "UnblendedCost": {
                            "Amount": "120.50",
                            "Unit": "USD"
                        }
                    }
                }
            ]
        }
    ]
}

# Extract the fields required by our data contract.
for day in sample_response["ResultsByTime"]:
    date = day["TimePeriod"]["Start"]

    for group in day["Groups"]:
        service = group["Keys"][0]
        usage_type = group["Keys"][1]

        cost_data = group["Metrics"]["UnblendedCost"]
        daily_cost_usd = round(float(cost_data["Amount"]), 2)
        currency = cost_data["Unit"]

        env_tag = "prod-us-east-1"

        extracted_record = {
            "date": date,
            "service": service,
            "usage_type": usage_type,
            "daily_cost_usd": daily_cost_usd,
            "currency": currency,
            "env_tag": env_tag,
        }

        expected_record = {
            "date": "2026-02-01",
            "service": "EC2",
            "usage_type": "BoxUsage:m6i.large",
            "daily_cost_usd": 120.50,
            "currency": "USD",
            "env_tag": "prod-us-east-1",
        }

        assert extracted_record == expected_record

        print("AWS Cost Explorer schema test passed!")
        print(extracted_record)
