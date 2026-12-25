select *
from {{ ref('int_finance__monthly_cash_movements') }}
where
    period is null
    or currency is null
    or cash_inflows is null
    or cash_outflows is null
    or net_cash_movement is null
    or cash_transaction_count is null
    or cash_inflows < 0
    or cash_outflows < 0
    or cash_transaction_count <= 0