with invoices as (

    select
        invoice_id,
        vendor_id,
        vendor_name,
        invoice_number,
        invoice_date,
        due_date,
        currency,
        invoice_amount,
        amount_paid,
        outstanding_amount,
        invoice_status
    from {{ ref('stg_finance__ap_invoices') }}

),

aging as (

    select
        invoice_id,
        vendor_id,
        vendor_name,
        invoice_number,
        invoice_date,
        due_date,
        currency,
        invoice_amount,
        amount_paid,
        outstanding_amount,
        invoice_status,

        date_diff(date '2026-12-31', due_date, day) as days_past_due,

        case
            when outstanding_amount <= 0 then 'paid'
            when due_date >= date '2026-12-31' then 'not_due'
            when date_diff(date '2026-12-31', due_date, day) between 1 and 30 then '1-30_days'
            when date_diff(date '2026-12-31', due_date, day) between 31 and 60 then '31-60_days'
            when date_diff(date '2026-12-31', due_date, day) between 61 and 90 then '61-90_days'
            else 'over_90_days'
        end as aging_bucket

    from invoices

)

select *
from aging
where outstanding_amount > 0