with billing as (

    select
        date_trunc(date(usage_start_time), month) as period,
        project_id,
        project_name,
        project_environment,
        service_id,
        service_description,
        currency,
        sum(gross_cost) as gross_cost,
        sum(credits) as credits,
        sum(net_cost) as net_cost,
        count(*) as billing_line_count
    from {{ ref('stg_finops__billing_export') }}
    group by 1, 2, 3, 4, 5, 6, 7

),

allocation_rules as (

    select *
    from {{ ref('stg_finops__cost_allocation_rules') }}

)

select
    billing.period,
    billing.project_id,
    billing.project_name,
    billing.project_environment,
    billing.service_id,
    billing.service_description,
    coalesce(rules.department, 'Unallocated') as department,
    coalesce(rules.cost_centre, 'Unallocated') as cost_centre,
    rules.allocation_rule_id,
    rules.allocation_method,
    coalesce(rules.allocation_percentage, 0) as allocation_percentage,
    billing.currency,
    billing.gross_cost,
    billing.credits,
    billing.net_cost,
    billing.net_cost * coalesce(rules.allocation_percentage, 0) / 100
        as allocated_net_cost,
    billing.billing_line_count
from billing
left join allocation_rules as rules
    on billing.service_id = rules.service_id
    and billing.period between
        date_trunc(rules.effective_start_date, month)
        and date_trunc(rules.effective_end_date, month)