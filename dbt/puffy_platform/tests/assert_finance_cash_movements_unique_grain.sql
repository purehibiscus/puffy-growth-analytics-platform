select
    period,
    currency,
    count(*) as row_count
from {{ ref('int_finance__monthly_cash_movements') }}
group by
    period,
    currency
having count(*) != 1