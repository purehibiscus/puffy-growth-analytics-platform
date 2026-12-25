with monthly_costs as (

    select
        period,
        currency,
        sum(gross_cost) as gross_cost,
        sum(credits) as credits,
        sum(net_cost) as actual_cloud_cost,
        sum(budget_amount) as cloud_budget,
        sum(budget_variance) as budget_variance,
        count(distinct service_id) as services_monitored
    from {{ ref('mart_finops__monthly_service_costs') }}
    group by 1, 2

),

project_allocation as (

    select
        date_trunc(period, month) as period,
        currency,
        sum(allocated_net_cost) as allocated_cloud_cost,
        count(distinct project_id) as projects_monitored,
        count(distinct department) as departments_allocated
    from {{ ref('mart_finops__project_cost_allocation') }}
    group by 1, 2

),

optimization as (

    select
        date_trunc(recommendation_date, month) as period,
        currency,
        count(*) as optimization_opportunities,
        countif(lower(priority) = 'high') as high_priority_opportunities,
        sum(estimated_monthly_savings) as estimated_monthly_savings
    from {{ ref('mart_finops__optimization_opportunities') }}
    group by 1, 2

)

select
    costs.period,
    costs.currency,
    costs.gross_cost,
    costs.credits,
    costs.actual_cloud_cost,
    costs.cloud_budget,
    costs.budget_variance,
    safe_divide(costs.budget_variance, costs.cloud_budget) * 100
        as budget_variance_pct,
    costs.services_monitored,
    allocation.allocated_cloud_cost,
    allocation.projects_monitored,
    allocation.departments_allocated,
    coalesce(optimization.optimization_opportunities, 0)
        as optimization_opportunities,
    coalesce(optimization.high_priority_opportunities, 0)
        as high_priority_opportunities,
    coalesce(optimization.estimated_monthly_savings, 0)
        as estimated_monthly_savings,
    coalesce(optimization.estimated_monthly_savings, 0) * 12
        as estimated_annual_savings
from monthly_costs as costs
left join project_allocation as allocation
    on costs.period = allocation.period
    and costs.currency = allocation.currency
left join optimization
    on costs.period = optimization.period
    and costs.currency = optimization.currency