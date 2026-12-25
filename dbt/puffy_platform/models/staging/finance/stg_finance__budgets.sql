with source as (

    select *
    from {{ source('finance_raw', 'budgets') }}

),

renamed as (

    select
        cast(budget_id as string) as budget_id,
        cast(budget_year as int64) as budget_year,
        cast(budget_month as int64) as budget_month,
        cast(period as string) as period,
        trim(department) as department,
        cast(account_code as string) as account_code,
        trim(account_name) as account_name,
        upper(trim(currency)) as currency,
        cast(budget_amount as numeric) as budget_amount,
        lower(trim(budget_version)) as budget_version

    from source

)

select *
from renamed