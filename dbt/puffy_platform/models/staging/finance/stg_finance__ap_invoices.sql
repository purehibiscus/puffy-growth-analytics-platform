with source as (

    select *
    from {{ source('finance_raw', 'ap_invoices') }}

),

renamed as (

    select
        cast(invoice_id as string) as invoice_id,
        cast(vendor_id as string) as vendor_id,
        trim(vendor_name) as vendor_name,
        trim(invoice_number) as invoice_number,
        cast(invoice_date as date) as invoice_date,
        cast(due_date as date) as due_date,
        upper(trim(currency)) as currency,
        cast(invoice_amount as numeric) as invoice_amount,
        cast(amount_paid as numeric) as amount_paid,
        cast(outstanding_amount as numeric) as outstanding_amount,
        lower(trim(invoice_status)) as invoice_status,
        cast(journal_entry_id as string) as journal_entry_id

    from source

)

select *
from renamed