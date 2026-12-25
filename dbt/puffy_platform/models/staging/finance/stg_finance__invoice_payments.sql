with source as (

    select *
    from {{ source('finance_raw', 'invoice_payments') }}

),

renamed as (

    select
        cast(payment_id as string) as payment_id,
        cast(invoice_id as string) as invoice_id,
        cast(vendor_id as string) as vendor_id,
        cast(payment_date as date) as payment_date,
        lower(trim(payment_method)) as payment_method,
        trim(payment_reference) as payment_reference,
        upper(trim(currency)) as currency,
        cast(payment_amount as numeric) as payment_amount,
        cast(journal_entry_id as string) as journal_entry_id

    from source

)

select *
from renamed