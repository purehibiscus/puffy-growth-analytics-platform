with source as (

    select *
    from {{ source('finance_raw', 'gl_journal_lines') }}

),

renamed as (

    select
        cast(journal_line_id as string) as journal_line_id,
        cast(journal_entry_id as string) as journal_entry_id,
        cast(account_code as string) as account_code,
        trim(account_name) as account_name,
        trim(description) as description,
        cast(debit as numeric) as debit,
        cast(credit as numeric) as credit,
        upper(trim(currency)) as currency

    from source

)

select *
from renamed