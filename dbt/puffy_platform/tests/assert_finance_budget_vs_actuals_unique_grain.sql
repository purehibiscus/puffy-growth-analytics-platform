select
    period,
    currency,
    account_code,
    count(*) as row_count
from {{ ref('mart_finance__budget_vs_actuals') }}
group by
    period,
    currency,
    account_code
having count(*) != 1