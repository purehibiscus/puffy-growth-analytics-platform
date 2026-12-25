select
    period,
    project_id,
    service_id,
    sum(allocation_percentage) as total_allocation_percentage,
    countif(department = 'Unallocated') as unallocated_rows
from {{ ref('mart_finops__project_cost_allocation') }}
group by 1, 2, 3
having
    abs(sum(allocation_percentage) - 100) > 0.01
    or countif(department = 'Unallocated') > 0