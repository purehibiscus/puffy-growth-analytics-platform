# Changelog

All notable project changes are documented in this file.

## [Unreleased]

### Fixed - 2026-12-03

#### GA4 synthetic session identity correction

- Corrected the synthetic GA4 dataset to eliminate session ID collisions across different users.
- Standardized `user_id` as a string identifier, preserving values such as `USR-0041906`.
- Replaced the BigQuery production source `growthanalytics.raw_ga4_events` with the corrected dataset.
- Preserved the original 520,000-row source in `growthanalytics.raw_ga4_events_original_backup_pre_correction`.
- Retained the corrected upload in `growthanalytics.raw_ga4_events_corrected_staging` during validation.

#### Data integrity validation

| Validation | Result |
|---|---:|
| Total events | 520,000 |
| Unique event IDs | 520,000 |
| Unique sessions | 122,998 |
| Unique users | 55,210 |
| Null required identity fields | 0 |
| Duplicate event IDs | 0 |
| Sessions shared by multiple users | 0 |
| Purchases missing required funnel stages | 0 |
| Purchases with invalid stage order | 0 |

#### dbt rebuild and testing

Successfully rebuilt five GA4 models:

- `stg_ga4_events`
- `fct_ga4_sessions`
- `fct_ga4_sequential_funnel_sessions`
- `mart_ga4_acquisition_daily`
- `mart_ga4_funnel_daily`

All 24 selected dbt data tests passed, with zero failures, warnings, or errors.

#### Reconciled downstream metrics

**Acquisition mart**

| Metric | Rebuilt value |
|---|---:|
| Sessions | 122,998 |
| Summed daily users | 122,989 |
| Total events | 520,000 |
| Purchase sessions | 21,048 |
| Purchase events | 21,048 |

**Funnel mart**

| Metric | Rebuilt value |
|---|---:|
| Total sessions | 122,998 |
| Product-view sessions | 122,998 |
| Add-to-cart sessions | 61,562 |
| Checkout sessions | 40,068 |
| Payment-info sessions | 28,047 |
| Purchase sessions | 21,048 |

The previous acquisition and funnel session totals of 519,970 were superseded by the corrected session identity grain.

**Backup retention note:** The original BigQuery backup is subject to the project's 60-day sandbox table expiration policy because billing is not enabled. It is not a permanent archive.