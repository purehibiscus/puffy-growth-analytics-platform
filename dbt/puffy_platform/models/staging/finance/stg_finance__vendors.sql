with source as (

    select *
    from {{ source('finance_raw', 'vendors') }}

),

renamed as (

    select
        cast(vendor_id as string) as vendor_id,
        trim(vendor_name) as vendor_name,
        lower(trim(vendor_type)) as vendor_type,
        cast(payment_terms_days as int64) as payment_terms_days,
        upper(trim(currency)) as currency,
        upper(trim(country)) as country,
        cast(is_active as bool) as is_active

    from source

)

select *
from renamed