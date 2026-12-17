# CostDetective: API Discovery & Data Contract

Defines how raw AWS Cost Explorer, Kubernetes, Terraform, and Git payloads map into CostDetective's normalized dataset schemas.

---

## 1. Raw API to CostDetective Schema Mapping

| Source | Raw API / CLI Path | CostDetective Field | Type | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **AWS Cost Explorer**<br>(`ce:GetCostAndUsage`) | `ResultsByTime[].TimePeriod.Start` | `date` | `str` | ISO `YYYY-MM-DD` |
| **AWS Cost Explorer** | `ResultsByTime[].Groups[].Keys[0]` | `service` | `str` | `EC2`, `S3`, `RDS`, `Lambda`, `NAT Gateway` |
| **AWS Cost Explorer** | `Groups[].Keys[1]` *(UsageType)* | `usage_type` | `str` | Service billing dimension from `scenario_bible.md` |
| **AWS Cost Explorer** | `Groups[].Metrics.UnblendedCost.Amount` | `daily_cost_usd` | `float` | Cast from API string; rounded to 2 decimals |
| **AWS Cost Explorer** | `Groups[].Metrics.UnblendedCost.Unit` | `currency` | `str` | Fixed `"USD"` |
| **AWS Cost Explorer** | `ResourceTags` (`env`) | `env_tag` | `str` | Fixed `"prod-us-east-1"` |
| **Kubernetes API**<br>(`CoreV1Api` / `AppsV1Api`) | `items[].status.conditions` (`Ready=True`) | `ready_nodes` | `int` | Count of active cluster nodes |
| **Kubernetes API** | `items[].spec.replicas` / `status.readyReplicas` | `active_pods` | `int` | Running workload pods |
| **Kubernetes API** | `items[].status.phase` / `containerStatuses` | `error_pods` | `int` | Pods in `Pending` or `ImagePullBackOff` |
| **Terraform Plan JSON**<br>(`terraform show -json`) | `resource_changes[].address` | `resource_address` | `str` | e.g., `aws_eks_node_group.primary` |
| **Terraform Plan JSON** | `resource_changes[].change.before` / `after` | `attribute_diff` | `dict` | Changed key, `old_value`, `new_value` |
| **Git CLI**<br>(`git log -p`) | `commit`, `Author`, `Date`, `Subject`, `diff` | `commit_record` | `dict` | Linked by `YYYY-MM-DD` date |

---

## 2. Week 1 CSV Contract: `data/billing.csv`

* **Encoding:** UTF-8 with header row
* **Row Count:** `60 days × 5 services = 300` data rows (`301` lines total)
* **Sort Order:** Ascending by `date`, then ascending by `service` (`EC2`, `Lambda`, `NAT Gateway`, `RDS`, `S3`)

| Column | Format / Allowed Values | Example |
| :--- | :--- | :--- |
| `date` | `YYYY-MM-DD` (`2026-02-01` to `2026-04-01`) | `2026-02-18` |
| `service` | `EC2`, `S3`, `RDS`, `Lambda`, `NAT Gateway` | `EC2` |
| `usage_type` | Matches `docs/scenario_bible.md` | `BoxUsage:m6i.large` |
| `daily_cost_usd` | Non-negative `float` (2 decimal places) | `311.80` |
| `currency` | `"USD"` | `USD` |
| `env_tag` | `"prod-us-east-1"` | `prod-us-east-1` |

### Sample Rows (`SCN-01` Transition)

```csv
date,service,usage_type,daily_cost_usd,currency,env_tag
2026-02-17,EC2,BoxUsage:m6i.large,118.42,USD,prod-us-east-1
2026-02-17,Lambda,AWS-Lambda-GB-Second,14.85,USD,prod-us-east-1
2026-02-17,NAT Gateway,NatGateway-Bytes,24.10,USD,prod-us-east-1
2026-02-17,RDS,InstanceUsage:db.r6g.large,76.20,USD,prod-us-east-1
2026-02-17,S3,TimedStorage-ByteHrs,39.95,USD,prod-us-east-1
2026-02-18,EC2,BoxUsage:m6i.large,311.80,USD,prod-us-east-1
2026-02-18,Lambda,AWS-Lambda-GB-Second,15.30,USD,prod-us-east-1
2026-02-18,NAT Gateway,NatGateway-Bytes,25.60,USD,prod-us-east-1
2026-02-18,RDS,InstanceUsage:db.r6g.large,74.90,USD,prod-us-east-1
2026-02-18,S3,TimedStorage-ByteHrs,40.15,USD,prod-us-east-1
```

---

## 3. Generator Function Contract (`generators/billing_generator.py`)

```python
def generate_billing_data(
    scenario_id: str = "SCN-01",
    start_date: str = "2026-02-01",
    num_days: int = 60,
    seed: int = 42,
    output_path: str = "data/billing.csv",
) -> list[dict]:
    ...
```

---

## 4. Mentee API Probe Sign-Off Checklist (Task 1.3)

- [X] **AWS Cost Explorer:** Confirmed `ResultsByTime[].Groups[].Metrics.UnblendedCost.Amount` returns a string that must be cast to `float`.
- [X] **Kubernetes API:** Confirmed `V1Node` (`status.capacity`, `status.conditions`) and `V1Deployment` (`spec.replicas`, `status.ready_replicas`) structure.
- [X] **Terraform Plan JSON:** Confirmed `resource_changes[].change.before` and `change.after` structure in `terraform show -json`.
- [X] **Determinism:** Confirmed running `generate_billing_data(scenario_id="SCN-01", seed=42)` twice produces identical `data/billing.csv` files.