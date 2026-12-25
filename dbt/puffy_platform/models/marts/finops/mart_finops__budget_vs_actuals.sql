select
    period,
    service_id,
    service_description,
    currency,
    budget_amount,
    gross_cost,
    credits,
    net_cost as actual_cost,
    budget_variance,
    budget_variance_pct,
    case
        when budget_amount = 0 and net_cost > 0 then 'No Budget'
        when budget_variance > 0 then 'Over Budget'
        when budget_variance < 0 then 'Under Budget'
        else 'On Budget'
    end as budget_status,
    billing_line_count,
    project_count,
    sku_count
from {{ ref('mart_finops__monthly_service_costs') }}