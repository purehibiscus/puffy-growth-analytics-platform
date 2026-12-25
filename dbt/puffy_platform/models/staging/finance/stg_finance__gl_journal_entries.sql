with source as (

    select *
    from {{ source('finance_raw', 'gl_journal_entries') }}

),

renamed as (

    select
        cast(journal_entry_id as string) as journal_entry_id,
        cast(journal_date as date) as journal_date,
        cast(period as string) as period,
        lower(trim(source_system)) as source_system,
        cast(source_document_id as string) as source_document_id,
        trim(description) as description,
        lower(trim(status)) as status,
        upper(trim(currency)) as currency

    from source

)

select *
from renamed