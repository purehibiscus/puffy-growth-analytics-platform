Puffy E-Commerce Experimentation Synthetic Data

Privacy-safe synthetic data for the e-commerce experimentation project.

All records are fictional and generated with deterministic seed 42.
Do not represent this as real Puffy data.

GA4 Events Dataset

Primary dataset: `ga4_events.csv`

The GA4 dataset contains 520,000 synthetic events generated using:

- Generator: `scripts/generate_ga4_events.py`
- Seed: `42`
- Generation period: 60 days
- Output schema: 20 columns

Session Identity Correction

The original dataset contained session IDs shared by multiple users.
This made session-level analysis and sequential funnel calculations unreliable.

The corrected dataset enforces the following identity rules:

- Each `session_id` belongs to exactly one `user_id`.
- The analytical session grain is `(user_id, session_id)`.
- Events within a session are chronologically ordered.
- Experiment assignments remain consistent for each user and experiment across sessions.

Validation Results

The promoted dataset passed the following checks:

- 520,000 events.
- 520,000 unique event IDs.
- 122,998 unique sessions.
- 55,210 unique users.
- No session IDs shared by multiple users.
- No null required identity fields.
- No duplicate event IDs.
- No session timestamp-order violations.
- No purchases missing required earlier funnel stages.
- No inconsistent session-level traffic or experiment attributes.

The project Python regression suite passed all 124 tests.

The configured BigQuery development warehouse also passed 13 dbt model runs and 67 dbt data tests during the validation workflow. The local CSV promotion does not automatically reload the BigQuery raw source table.

Retained Files

- `ga4_events.csv`: promoted corrected dataset.
- `ga4_events_corrected_candidate.csv`: retained copy of the corrected candidate.
- `ga4_events_original_backup_pre_correction.csv`: backup of the original dataset before correction.

The original backup is retained for traceability and rollback.

Data Limitations

These datasets are synthetic and intended for software development,
analytics demonstrations, testing, and portfolio projects.

Their distributions and conversion rates should not be interpreted
as real-world business performance.