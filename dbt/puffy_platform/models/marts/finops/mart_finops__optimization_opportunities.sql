select
    recommendation_id,
    recommendation_date,
    service_description,
    recommendation_name,
    priority,
    estimated_monthly_savings,
    currency,
    recommendation_status,
    description,
    data_type
from {{ ref('stg_finops__optimization_opportunities') }}