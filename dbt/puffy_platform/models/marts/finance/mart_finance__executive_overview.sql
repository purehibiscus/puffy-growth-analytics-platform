with pnl as (

    select
        period,
        currency,
        gross_revenue,
        discounts_and_returns,
        net_revenue,
        cost_of_goods_sold,
        gross_profit,
        operating_expenses,
        operating_income
    from {{ ref('mart_finance__monthly_pnl') }}

),

cash as (

    select
        period,
        currency,
        cash_inflows,
        cash_outflows,
        net_cash_movement,
        cash_transaction_count
    from {{ ref('int_finance__monthly_cash_movements') }}

),

budget as (

    select
        period,
        currency,
        sum(budget_amount) as approved_budget,
        sum(actual_amount) as budgeted_expense_actual,
        sum(variance_amount) as budget_variance
    from {{ ref('mart_finance__budget_vs_actuals') }}
    group by period, currency

)

select
    pnl.period,
    pnl.currency,

    pnl.gross_revenue,
    pnl.discounts_and_returns,
    pnl.net_revenue,
    pnl.cost_of_goods_sold,
    pnl.gross_profit,
    pnl.operating_expenses,
    pnl.operating_income,

    cash.cash_inflows,
    cash.cash_outflows,
    cash.net_cash_movement,
    cash.cash_transaction_count,

    budget.approved_budget,
    budget.budgeted_expense_actual,
    budget.budget_variance

from pnl
left join cash
    on pnl.period = cash.period
    and pnl.currency = cash.currency
left join budget
    on pnl.period = budget.period
    and pnl.currency = budget.currency