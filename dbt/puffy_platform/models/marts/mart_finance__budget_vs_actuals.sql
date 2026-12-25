with budgets as (

    select
        period,
        currency,
        department,
        account_code,
        account_name,
        budget_version,
        sum(budget_amount) as budget_amount

    from {{ ref('stg_finance__budgets') }}

    where budget_version = 'approved_v1'

    group by
        period,
        currency,
        department,
        account_code,
        account_name,
        budget_version

),

actuals as (

    select
        period,
        currency,
        account_code,
        account_name,
        sum(net_debit_balance) as actual_amount

    from {{ ref('int_finance__monthly_account_balances') }}

    where account_code in (
        '6100',
        '6200',
        '6300',
        '6400',
        '6500',
        '6600'
    )

    group by
        period,
        currency,
        account_code,
        account_name

),

budget_performance as (

    select
        b.period,
        b.currency,
        b.department,
        b.account_code,
        b.account_name,
        b.budget_version,

        b.budget_amount,
        coalesce(a.actual_amount, 0) as actual_amount,

        b.budget_amount
            - coalesce(a.actual_amount, 0) as variance_amount,

        safe_divide(
            b.budget_amount - coalesce(a.actual_amount, 0),
            b.budget_amount
        ) * 100 as variance_percentage,

        safe_divide(
            coalesce(a.actual_amount, 0),
            b.budget_amount
        ) * 100 as budget_utilization_percentage

    from budgets b

    left join actuals a
        on b.period = a.period
        and b.currency = a.currency
        and b.account_code = a.account_code

)

select *
from budget_performance