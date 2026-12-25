with source as (

    select *
    from {{ source('finops_raw', 'gcp_cost_allocation_rules') }}

),

renamed as (

    select
        cast(allocation_rule_id as string) as allocation_rule_id,
        cast(service_id as string) as service_id,
        cast(service_description as string) as service_description,
        cast(department as string) as department,
        cast(cost_centre as string) as cost_centre,
        cast(allocation_method as string) as allocation_method,
        cast(allocation_percentage as numeric) as allocation_percentage,
        cast(effective_start_date as date) as effective_start_date,
        cast(effective_end_date as date) as effective_end_date
    from source

)

select * from renamed