# CostDetective Data Contract

## Week 1 and Week 2 billing CSV

All generated billing CSV files use UTF-8, a header row, and this exact column order:

`date,service,usage_type,daily_cost_usd,currency,env_tag`

| Column | Requirement |
| --- | --- |
| `date` | ISO `YYYY-MM-DD` |
| `service` | `EC2`, `Lambda`, `NAT Gateway`, `RDS`, or `S3` |
| `usage_type` | Matches the service in `docs/scenario_bible.md` |
| `daily_cost_usd` | Non-negative USD number, serialized to two decimal places |
| `currency` | `USD` |
| `env_tag` | `prod-us-east-1` |

Rows must be sorted ascending by `date`, then `service`. The default 60-day window starts on `2026-02-01` and ends on `2026-04-01`, with 300 data rows.

## Detector input and output

`detect_anomalies` receives a DataFrame with the six billing columns above. It returns dictionaries in ascending date/service order with: `date`, `service`, `baseline_cost_usd`, `actual_cost_usd`, `pct_change`, `z_score`, and `summary`.

All numeric output values must be finite Python `float` values. A zero baseline gives `pct_change = 0.0`; a zero standard deviation produces no anomaly instead of `NaN` or infinity.
