with account_balances as (

    select *
    from {{ ref('int_finance__monthly_account_balances') }}

),

chart_of_accounts as (

    select
        account_code,
        account_type,
        account_group
    from {{ ref('stg_finance__chart_of_accounts') }}

),

classified_balances as (

    select
        ab.period,
        ab.currency,
        ab.account_code,
        coa.account_type,
        coa.account_group,

        case
            when coa.account_type = 'revenue'
                then ab.net_credit_balance
            else 0
        end as gross_revenue,

        case
            when coa.account_type = 'contra_revenue'
                then ab.net_debit_balance
            else 0
        end as contra_revenue,

        case
            when coa.account_group = 'cost of sales'
                then ab.net_debit_balance
            else 0
        end as cost_of_goods_sold,

        case
            when coa.account_group = 'operating expenses'
                then ab.net_debit_balance
            else 0
        end as operating_expenses

    from account_balances ab

    inner join chart_of_accounts coa
        on ab.account_code = coa.account_code

),

monthly_pnl as (

    select
        period,
        currency,

        sum(gross_revenue) as gross_revenue,
        sum(contra_revenue) as discounts_and_returns,

        sum(gross_revenue) - sum(contra_revenue)
            as net_revenue,

        sum(cost_of_goods_sold) as cost_of_goods_sold,

        sum(gross_revenue)
            - sum(contra_revenue)
            - sum(cost_of_goods_sold)
            as gross_profit,

        sum(operating_expenses) as operating_expenses,

        sum(gross_revenue)
            - sum(contra_revenue)
            - sum(cost_of_goods_sold)
            - sum(operating_expenses)
            as operating_income

    from classified_balances

    group by
        period,
        currency

)

select *
from monthly_pnl