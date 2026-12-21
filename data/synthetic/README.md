Puffy E-Commerce Experimentation Synthetic Data

Privacy-safe synthetic data for the e-commerce experimentation project.

All records are fictional and generated with deterministic seed 42.
Do not represent this as real Puffy data.

Customer Dataset Restoration

The original customer source file, `customers.csv`, contains 25,000 synthetic customer records. During BigQuery restoration, 14,836 missing loyalty-tier values represented as the literal string `None` were normalized to null values for correct ingestion.

The restored upload file is:

* `customers_cleaned.csv`

Validation confirmed:

* 25,000 records and 25,000 unique customer IDs.
* The original 10-column schema was preserved.
* All 14,836 missing loyalty-tier values were normalized to null.
* No literal `None` values remain in the cleaned file.
* The original `customers.csv` remains unchanged.

The cleaned file was used to restore `growthanalytics.raw_customers` in BigQuery. This is a controlled restoration artifact, not an automatic ingestion pipeline.

GA4 Events Dataset

Primary dataset: `ga4_events.csv`

The GA4 dataset contains 520,000 synthetic events generated using:

* Generator: `scripts/generate_ga4_events.py`
* Seed: `42`
* Generation period: 60 days
* Output schema: 20 columns

Session Identity Correction

The original dataset contained session IDs shared by multiple users.
This made session-level analysis and sequential funnel calculations unreliable.

The corrected dataset enforces the following identity rules:

* Each `session_id` belongs to exactly one `user_id`.
* The analytical session grain is `(user_id, session_id)`.
* Events within a session are chronologically ordered.
* Experiment assignments remain consistent for each user and experiment across sessions.

Validation Results

The promoted dataset passed the following checks:

* 520,000 events.
* 520,000 unique event IDs.
* 122,998 unique sessions.
* 55,210 unique users.
* No session IDs shared by multiple users.
* No null required identity fields.
* No duplicate event IDs.
* No session timestamp-order violations.
* No purchases missing required earlier funnel stages.
* No inconsistent session-level traffic or experiment attributes.

The project Python regression suite passed all 124 tests.

The configured BigQuery development warehouse also passed 13 dbt model runs and 67 dbt data tests during the validation workflow. The local CSV promotion does not automatically reload the BigQuery raw source table.

Retained Files

* `ga4_events.csv`: promoted corrected dataset.
* `ga4_events_corrected_candidate.csv`: retained copy of the corrected candidate.
* `ga4_events_original_backup_pre_correction.csv`: backup of the original dataset before correction.

The original backup is retained for traceability and rollback.

Data Limitations

These datasets are synthetic and intended for software development,
analytics demonstrations, testing, and portfolio projects.

Their distributions and conversion rates should not be interpreted
as real-world business performance.


## Shopify V2 Dataset

### Overview

`shopify_v2/` contains an expanded, privacy-safe synthetic Shopify dataset designed for e-commerce analytics, revenue reconciliation, lifecycle analysis, and analytics engineering demonstrations.

All records are fictional. This dataset is separate from the original V1 Shopify source files.

### Generation

- **Generator:** `scripts/generate_shopify_v2.py`
- **Default seed:** `42`
- **Orders:** 30,000
- **Order items:** 57,600
- **Generation period:** 60 days
- **Start date:** 2026-06-01
- **End date (exclusive):** 2026-07-31
- **Currency:** USD

Generate the dataset using:

```cmd
python scripts\generate_shopify_v2.py --orders 30000 --seed 42 --days 60
```

### Retained Files

- `shopify_v2/shopify_orders_v2.csv`: order-level financial, lifecycle, payment, shipping, and marketing attributes.
- `shopify_v2/shopify_order_items_v2.csv`: order-line product, quantity, fulfillment, discount, revenue, margin, and refund attributes.
- `shopify_v2/generation_metadata.json`: generation parameters, source counts, distributions, assumptions, row counts, and SHA-256 checksums.

### Dataset Characteristics

**Basket sizes**

| Lines per order | Orders |
|---|---:|
| 1 | 12,000 |
| 2 | 10,500 |
| 3 | 5,400 |
| 4 | 2,100 |

**Lifecycle scenarios**

| Scenario | Orders |
|---|---:|
| Paid and fulfilled | 21,000 |
| Partially refunded | 2,100 |
| Cancelled before capture | 900 |
| Paid and partially fulfilled | 1,500 |
| Pending and unfulfilled | 1,500 |
| Refunded after fulfillment | 900 |
| Paid and unfulfilled | 1,500 |
| Cancelled after capture | 600 |

**Coupons**

| Coupon | Orders |
|---|---:|
| NONE | 17,445 |
| WELCOME10 | 4,136 |
| SAVE15 | 2,945 |
| SUMMER25 | 2,733 |
| BUNDLE20 | 2,741 |

### Financial and Lifecycle Rules

- Order subtotals reconcile to their line-item gross values.
- Order discounts reconcile to line-level discounts.
- Net revenue equals amount captured less refunds.
- Free shipping has a zero shipping charge.
- BUNDLE20 applies only to baskets containing at least two product lines.
- Fulfilled quantities cannot exceed ordered quantities.
- Cancelled and unfulfilled orders have zero fulfilled quantities.
- Refunds can occur after fulfillment and delivery.
- A financial refund does not necessarily imply a physical product return.

### Validation

The generator and its outputs underwent the following validation:

- 34 dedicated Shopify V2 generator unit tests passed.
- Full project regression suite: 158 tests passed.
- 30,000 order records and 57,600 order-item records verified.
- Order and item identifiers checked for uniqueness.
- Order-to-item relationships checked for orphaned records.
- Order-level and item-level financial reconciliation passed.
- Lifecycle timestamp and fulfillment consistency checks passed.
- Metadata row counts and SHA-256 checksums independently verified.
- Independent generation runs with seed 42 produced byte-for-byte identical CSV outputs.

### Data Limitations

This dataset is synthetic and intended for software development, testing, analytics demonstrations, and portfolio projects.

Its distributions, financial values, marketing attributes, and lifecycle frequencies are generated assumptions. They must not be interpreted as actual Puffy business performance or real customer behavior.

The V2 dataset does not automatically replace the existing V1 source files or update the BigQuery warehouse. Warehouse integration requires a separate controlled loading and validation process.

Temporary integration and reproducibility test outputs are not part of the canonical dataset.