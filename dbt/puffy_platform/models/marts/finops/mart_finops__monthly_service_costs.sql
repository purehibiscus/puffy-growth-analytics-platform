with billing as (

    select
        parse_date('%Y%m', cast(invoice_month as string)) as period,
        service_id,
        service_description,
        currency,
        sum(gross_cost) as gross_cost,
        sum(credits) as credits,
        sum(net_cost) as net_cost,
        sum(usage_amount) as total_usage,
        count(*) as billing_line_count,
        count(distinct project_id) as project_count,
        count(distinct sku_id) as sku_count
    from {{ ref('stg_finops__billing_export') }}
    group by 1, 2, 3, 4

),

budgets as (

    select
        period,
        service_id,
        currency,
        sum(budget_amount) as budget_amount
    from {{ ref('stg_finops__cloud_budgets') }}
    group by 1, 2, 3

)

select
    billing.period,
    billing.service_id,
    billing.service_description,
    billing.currency,
    billing.gross_cost,
    billing.credits,
    billing.net_cost,
    billing.total_usage,
    billing.billing_line_count,
    billing.project_count,
    billing.sku_count,
    coalesce(budgets.budget_amount, 0) as budget_amount,
    billing.net_cost - coalesce(budgets.budget_amount, 0) as budget_variance,
    safe_divide(
        billing.net_cost - coalesce(budgets.budget_amount, 0),
        budgets.budget_amount
    ) as budget_variance_pct
from billing
left join budgets
    on billing.period = budgets.period
    and billing.service_id = budgets.service_id
    and billing.currency = budgets.currency