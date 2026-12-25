select
    period,
    service_id,
    currency,
    gross_cost,
    credits,
    net_cost
from {{ ref('mart_finops__monthly_service_costs') }}
where abs(gross_cost - credits - net_cost) > 0.01