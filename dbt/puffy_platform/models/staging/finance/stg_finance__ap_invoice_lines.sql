with source as (

    select *
    from {{ source('finance_raw', 'ap_invoice_lines') }}

),

renamed as (

    select
        cast(invoice_line_id as string) as invoice_line_id,
        cast(invoice_id as string) as invoice_id,
        cast(line_number as int64) as line_number,
        cast(account_code as string) as account_code,
        trim(account_name) as account_name,
        trim(department) as department,
        trim(description) as description,
        cast(quantity as numeric) as quantity,
        cast(unit_price as numeric) as unit_price,
        cast(line_amount as numeric) as line_amount

    from source

)

select *
from renamed