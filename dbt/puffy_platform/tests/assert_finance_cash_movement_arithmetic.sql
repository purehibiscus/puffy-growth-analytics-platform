select
    period,
    currency,
    cash_inflows,
    cash_outflows,
    net_cash_movement
from {{ ref('int_finance__monthly_cash_movements') }}
where abs(
    net_cash_movement - (cash_inflows - cash_outflows)
) > 0.01