with source as (

    select *
    from {{ source('finops_raw', 'gcp_detailed_billing_export') }}

),

renamed as (

    select
        cast(billing_account_id as string) as billing_account_id,
        cast(invoice_month as int64) as invoice_month,
        cast(usage_start_time as timestamp) as usage_start_time,
        cast(usage_end_time as timestamp) as usage_end_time,

        cast(project_id as string) as project_id,
        cast(project_name as string) as project_name,
        cast(project_environment as string) as project_environment,

        cast(service_id as string) as service_id,
        cast(service_description as string) as service_description,
        cast(sku_id as string) as sku_id,
        cast(sku_description as string) as sku_description,

        cast(usage_amount as numeric) as usage_amount,
        cast(usage_unit as string) as usage_unit,

        cast(cost as numeric) as gross_cost,
        cast(credits as numeric) as credits,
        cast(net_cost as numeric) as net_cost,

        cast(currency as string) as currency,
        cast(cost_type as string) as cost_type,
        cast(department as string) as department,
        cast(cost_centre as string) as cost_centre,

        cast(location_region as string) as location_region,
        cast(resource_name as string) as resource_name,
        cast(label_environment as string) as label_environment,
        cast(label_department as string) as label_department

    from source

)

select * from renamed