with allocation_totals as (

    select
        period,
        project_id,
        service_id,
        currency,
        sum(net_cost) as source_net_cost,
        sum(allocated_net_cost) as allocated_net_cost
    from {{ ref('mart_finops__project_cost_allocation') }}
    group by 1, 2, 3, 4

)

select
    period,
    project_id,
    service_id,
    currency,
    source_net_cost,
    allocated_net_cost
from allocation_totals
where abs(source_net_cost - allocated_net_cost) > 0.01