select
    period,
    service_id,
    currency,
    budget_amount,
    actual_cost,
    budget_variance
from {{ ref('mart_finops__budget_vs_actuals') }}
where abs(actual_cost - budget_amount - budget_variance) > 0.01