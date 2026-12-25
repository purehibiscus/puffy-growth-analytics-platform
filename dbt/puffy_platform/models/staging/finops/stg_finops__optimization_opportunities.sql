with source as (

    select *
    from {{ source('finops_raw', 'gcp_optimization_opportunities') }}

),

renamed as (

    select
        cast(recommendation_id as string) as recommendation_id,
        cast(recommendation_date as date) as recommendation_date,
        cast(service_description as string) as service_description,
        cast(recommendation_name as string) as recommendation_name,
        cast(priority as string) as priority,
        cast(estimated_monthly_savings as numeric) as estimated_monthly_savings,
        cast(currency as string) as currency,
        cast(recommendation_status as string) as recommendation_status,
        cast(description as string) as description,
        cast(data_type as string) as data_type
    from source

)

select * from renamed