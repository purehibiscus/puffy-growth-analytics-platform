select *
from {{ ref('mart_finance__budget_vs_actuals') }}
where
    abs(variance_amount - (budget_amount - actual_amount)) > 0.01
    or abs(
        variance_percentage
        - safe_divide(budget_amount - actual_amount, budget_amount) * 100
    ) > 0.01
    or abs(
        budget_utilization_percentage
        - safe_divide(actual_amount, budget_amount) * 100
    ) > 0.01