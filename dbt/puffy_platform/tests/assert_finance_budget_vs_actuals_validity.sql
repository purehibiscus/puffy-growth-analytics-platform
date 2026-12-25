select *
from {{ ref('mart_finance__budget_vs_actuals') }}
where
    period is null
    or currency is null
    or account_code is null
    or department is null
    or budget_amount is null
    or budget_amount <= 0
    or actual_amount is null
    or actual_amount < 0
    or variance_amount is null
    or variance_percentage is null
    or budget_utilization_percentage is null