with source as (

    select *
    from {{ source('finops_raw', 'gcp_cloud_budgets') }}

),

renamed as (

    select
        cast(budget_id as string) as budget_id,
        cast(period as date) as period,
        cast(invoice_month as int64) as invoice_month,
        cast(service_id as string) as service_id,
        cast(service_description as string) as service_description,
        cast(department as string) as department,
        cast(cost_centre as string) as cost_centre,
        cast(budget_amount as numeric) as budget_amount,
        cast(currency as string) as currency,
        cast(budget_version as string) as budget_version,
        cast(budget_status as string) as budget_status
    from source

)

select * from renamed