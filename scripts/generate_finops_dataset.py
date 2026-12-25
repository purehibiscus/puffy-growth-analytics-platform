
import csv
import random
from pathlib import Path
from datetime import date, datetime, timedelta
from calendar import monthrange

SEED = 20261223
random.seed(SEED)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "synthetic" / "finops"
OUTPUT.mkdir(parents=True, exist_ok=True)

CURRENCY = "USD"
BILLING_ACCOUNT_ID = "SYNTHETIC-BILLING-ACCOUNT-001"

PROJECTS = [
    {"id": "puffy-commerce-prod", "name": "Puffy Commerce Production", "environment": "production"},
    {"id": "puffy-analytics-prod", "name": "Puffy Analytics Production", "environment": "production"},
    {"id": "puffy-data-dev", "name": "Puffy Data Development", "environment": "development"},
]

SERVICES = [
    {
        "id": "service-bigquery",
        "description": "BigQuery",
        "department": "Data & Analytics",
        "cost_centre": "CC-DA-001",
        "base_daily_cost": 115,
        "skus": [
            ("BQ-SKU-001", "BigQuery Analysis", "TiB", 0.0),
            ("BQ-SKU-002", "BigQuery Storage", "GiB-month", 0.0),
        ],
    },
    {
        "id": "service-compute",
        "description": "Compute Engine",
        "department": "Engineering",
        "cost_centre": "CC-ENG-001",
        "base_daily_cost": 95,
        "skus": [
            ("CE-SKU-001", "Compute Instance Core", "hour", 0.0),
            ("CE-SKU-002", "Compute Instance RAM", "GiB-hour", 0.0),
        ],
    },
    {
        "id": "service-storage",
        "description": "Cloud Storage",
        "department": "Engineering",
        "cost_centre": "CC-ENG-001",
        "base_daily_cost": 32,
        "skus": [
            ("CS-SKU-001", "Standard Storage", "GiB-month", 0.0),
            ("CS-SKU-002", "Storage Operations", "10,000 operations", 0.0),
        ],
    },
    {
        "id": "service-network",
        "description": "Networking",
        "department": "Infrastructure",
        "cost_centre": "CC-INF-001",
        "base_daily_cost": 48,
        "skus": [
            ("NW-SKU-001", "Network Internet Egress", "GiB", 0.0),
            ("NW-SKU-002", "Load Balancing", "hour", 0.0),
        ],
    },
    {
        "id": "service-cloudrun",
        "description": "Cloud Run",
        "department": "Engineering",
        "cost_centre": "CC-ENG-001",
        "base_daily_cost": 28,
        "skus": [
            ("CR-SKU-001", "Cloud Run CPU", "vCPU-second", 0.0),
            ("CR-SKU-002", "Cloud Run Memory", "GiB-second", 0.0),
        ],
    },
    {
        "id": "service-monitoring",
        "description": "Cloud Monitoring",
        "department": "Infrastructure",
        "cost_centre": "CC-INF-001",
        "base_daily_cost": 18,
        "skus": [
            ("CM-SKU-001", "Monitoring Ingestion", "MiB", 0.0),
            ("CM-SKU-002", "Logging Storage", "GiB-month", 0.0),
        ],
    },
]

def write_csv(filename, rows):
    if not rows:
        raise ValueError(f"No rows generated for {filename}")

    path = OUTPUT / filename
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    return path

billing_rows = []
budget_rows = []
allocation_rows = []
optimization_rows = []

# Cost allocation rules: one primary owner per service.
for service in SERVICES:
    allocation_rows.append({
        "allocation_rule_id": f"ALLOC-{service['id']}",
        "service_id": service["id"],
        "service_description": service["description"],
        "department": service["department"],
        "cost_centre": service["cost_centre"],
        "allocation_method": "direct_service_attribution",
        "allocation_percentage": 100.0,
        "effective_start_date": "2026-01-01",
        "effective_end_date": "2026-12-31",
    })

# Monthly usage export: one record per day, project and SKU.
for month in range(1, 13):
    days = monthrange(2026, month)[1]
    invoice_month = f"2026{month:02d}"

    for day in range(1, days + 1):
        usage_date = date(2026, month, day)

        for project in PROJECTS:
            project_multiplier = {
                "puffy-commerce-prod": 1.25,
                "puffy-analytics-prod": 1.0,
                "puffy-data-dev": 0.35,
            }[project["id"]]

            for service in SERVICES:
                for sku_id, sku_description, usage_unit, _ in service["skus"]:
                    daily_variation = random.uniform(0.78, 1.25)
                    usage_amount = round(
                        random.uniform(10, 100) * project_multiplier, 4
                    )

                    gross_cost = (
                        service["base_daily_cost"]
                        * project_multiplier
                        * daily_variation
                        / len(service["skus"])
                    )

                    # Development environments receive occasional credits.
                    credit_rate = (
                        random.uniform(0.02, 0.12)
                        if project["environment"] == "development"
                        else random.uniform(0.00, 0.045)
                    )

                    cost = round(gross_cost, 6)
                    credits = round(cost * credit_rate, 6)
                    net_cost = round(cost - credits, 6)

                    billing_rows.append({
                        "billing_account_id": BILLING_ACCOUNT_ID,
                        "invoice_month": invoice_month,
                        "usage_start_time": datetime.combine(
                            usage_date, datetime.min.time()
                        ).isoformat(),
                        "usage_end_time": datetime.combine(
                            usage_date + timedelta(days=1),
                            datetime.min.time()
                        ).isoformat(),
                        "project_id": project["id"],
                        "project_name": project["name"],
                        "project_environment": project["environment"],
                        "service_id": service["id"],
                        "service_description": service["description"],
                        "sku_id": sku_id,
                        "sku_description": sku_description,
                        "usage_amount": usage_amount,
                        "usage_unit": usage_unit,
                        "cost": cost,
                        "credits": credits,
                        "net_cost": net_cost,
                        "currency": CURRENCY,
                        "cost_type": "regular",
                        "department": service["department"],
                        "cost_centre": service["cost_centre"],
                        "location_region": "us-central1",
                        "resource_name": f"{project['id']}/{sku_id}",
                        "label_environment": project["environment"],
                        "label_department": service["department"],
                    })

# Monthly budgets by service.
for month in range(1, 13):
    for service in SERVICES:
        monthly_budget = service["base_daily_cost"] * 30 * 3 * 1.12

        budget_rows.append({
            "budget_id": f"BUDGET-2026-{month:02d}-{service['id']}",
            "period": f"2026-{month:02d}-01",
            "invoice_month": f"2026{month:02d}",
            "service_id": service["id"],
            "service_description": service["description"],
            "department": service["department"],
            "cost_centre": service["cost_centre"],
            "budget_amount": round(monthly_budget, 2),
            "currency": CURRENCY,
            "budget_version": "approved_v1",
            "budget_status": "approved",
        })

# Illustrative optimization opportunities.
recommendations = [
    ("BigQuery query optimization", "BigQuery", "high", 850, "Reduce scanned data through partitioning and clustering."),
    ("BigQuery storage lifecycle", "BigQuery", "medium", 320, "Review long-term and inactive table storage."),
    ("Compute rightsizing", "Compute Engine", "high", 1250, "Review underutilized compute instances."),
    ("Compute scheduling", "Compute Engine", "medium", 680, "Schedule non-production workloads."),
    ("Cloud Storage lifecycle", "Cloud Storage", "medium", 240, "Move eligible objects to lower-cost storage classes."),
    ("Network egress review", "Networking", "high", 560, "Review avoidable cross-region and internet egress."),
    ("Cloud Run concurrency", "Cloud Run", "medium", 190, "Review CPU and memory allocation."),
    ("Monitoring retention", "Cloud Monitoring", "low", 95, "Review log retention and ingestion volume."),
    ("Development environment shutdown", "Compute Engine", "high", 420, "Stop idle development resources outside working hours."),
    ("BigQuery reservation review", "BigQuery", "medium", 510, "Evaluate workload capacity and reservation utilization."),
    ("Load balancer review", "Networking", "low", 110, "Identify unused forwarding rules and load balancers."),
    ("Logging volume optimization", "Cloud Monitoring", "medium", 145, "Reduce noisy or duplicated log ingestion."),
]

for index, item in enumerate(recommendations, start=1):
    name, service, priority, savings, description = item
    optimization_rows.append({
        "recommendation_id": f"OPT-2026-{index:03d}",
        "recommendation_date": "2026-12-01",
        "service_description": service,
        "recommendation_name": name,
        "priority": priority,
        "estimated_monthly_savings": savings,
        "currency": CURRENCY,
        "recommendation_status": "open",
        "description": description,
        "data_type": "synthetic_estimate",
    })

# Validate financial arithmetic and key relationships.
assert len(billing_rows) > 0
assert len(budget_rows) == 72
assert len(allocation_rows) == len(SERVICES)
assert len(optimization_rows) == 12

for row in billing_rows:
    assert abs(row["net_cost"] - (row["cost"] - row["credits"])) < 0.00001
    assert row["cost"] >= 0
    assert row["credits"] >= 0
    assert row["net_cost"] >= 0

assert len({
    (r["usage_start_time"], r["project_id"], r["sku_id"])
    for r in billing_rows
}) == len(billing_rows)

write_csv("gcp_detailed_billing_export.csv", billing_rows)
write_csv("gcp_cloud_budgets.csv", budget_rows)
write_csv("gcp_cost_allocation_rules.csv", allocation_rows)
write_csv("gcp_optimization_opportunities.csv", optimization_rows)

total_cost = round(sum(r["cost"] for r in billing_rows), 2)
total_credits = round(sum(r["credits"] for r in billing_rows), 2)
total_net_cost = round(sum(r["net_cost"] for r in billing_rows), 2)
total_budget = round(sum(r["budget_amount"] for r in budget_rows), 2)

print("Synthetic GCP FinOps dataset generation completed.")
print(f"Output directory: {OUTPUT}")
print(f"Seed: {SEED}")
print("Validation: PASS")
print("Row counts:")
print(f"  detailed_billing_export: {len(billing_rows):,}")
print(f"  cloud_budgets: {len(budget_rows):,}")
print(f"  cost_allocation_rules: {len(allocation_rows):,}")
print(f"  optimization_opportunities: {len(optimization_rows):,}")
print("Financial reconciliation:")
print(f"  gross_cost: ${total_cost:,.2f}")
print(f"  credits: ${total_credits:,.2f}")
print(f"  net_cost: ${total_net_cost:,.2f}")
print(f"  total_budget: ${total_budget:,.2f}")
print("Data classification: SYNTHETIC — NOT ACTUAL GOOGLE CLOUD BILLING")
