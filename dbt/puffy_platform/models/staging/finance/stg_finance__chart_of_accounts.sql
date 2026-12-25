with source as (

    select *
    from {{ source('finance_raw', 'chart_of_accounts') }}

),

renamed as (

    select
        cast(account_code as string) as account_code,
        trim(account_name) as account_name,
        lower(trim(account_type)) as account_type,
        lower(trim(normal_balance)) as normal_balance,
        lower(trim(account_group)) as account_group,
        cast(is_active as bool) as is_active,
        upper(trim(currency)) as currency

    from source

)

select *
from renamed