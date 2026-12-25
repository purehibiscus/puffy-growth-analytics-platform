select
    period,
    service_id,
    currency,
    count(*) as record_count
from {{ ref('mart_finops__monthly_service_costs') }}
group by 1, 2, 3
having count(*) > 1