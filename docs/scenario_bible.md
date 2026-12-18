# CostDetective Scenario Bible

Default window: `2026-02-01` through `2026-04-01`; environment: `prod-us-east-1`; currency: `USD`; default seed: `42`.

| Service | Usage type | Weekday mean | Weekend multiplier | Noise |
| --- | --- | ---: | ---: | ---: |
| EC2 | `BoxUsage:m6i.large` | 120 | 0.85 | +/-8% |
| RDS | `InstanceUsage:db.r6g.large` | 75 | 0.95 | +/-5% |
| S3 | `TimedStorage-ByteHrs` | 40 | 1.00 | +/-3% |
| NAT Gateway | `NatGateway-Bytes` | 25 | 0.80 | +/-10% |
| Lambda | `AWS-Lambda-GB-Second` | 15 | 0.75 | +/-12% |

| ID | Dates | Expected billing behaviour | Incident classification |
| --- | --- | --- | --- |
| SCN-01 | Feb 18-22 | EC2 stays near $310/day for all five days | True anomaly: autoscaling cap left at 8 |
| SCN-02 | Feb 25-Mar 2 | EC2 near $460/day | True anomaly: forgotten GPU instance |
| SCN-03 | Mar 3-5 | NAT Gateway near $190/day | True anomaly: image-pull transfer surge |
| SCN-04 | Mar 7-14 | S3 increases about $12/day from its baseline | True anomaly: lifecycle policy removed |
| SCN-05 | Mar 11-13 | EC2 and RDS both increase 85% | Expected/legitimate launch surge |

`billing_clean.csv` has the same baseline/noise model with no scenario adjustment. The Week 2 generator must preserve weekend behaviour outside an incident. A fixed-value incident target (SCN-01 to SCN-03) overrides weekend reduction while active.
