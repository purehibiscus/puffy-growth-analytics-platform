with journal_entries as (

    select
        journal_entry_id,
        period,
        status,
        source_system,
        description
    from {{ ref('stg_finance__gl_journal_entries') }}

),

cash_lines as (

    select
        journal_entry_id,
        account_code,
        debit,
        credit,
        currency
    from {{ ref('stg_finance__gl_journal_lines') }}
    where account_code = '1000'

),

monthly_cash_movements as (

    select
        je.period,
        cl.currency,

        sum(cl.debit) as cash_inflows,
        sum(cl.credit) as cash_outflows,

        sum(cl.debit - cl.credit) as net_cash_movement,

        count(distinct je.journal_entry_id) as cash_transaction_count

    from journal_entries je

    inner join cash_lines cl
        on je.journal_entry_id = cl.journal_entry_id

    where je.status = 'posted'

    group by
        je.period,
        cl.currency

)

select *
from monthly_cash_movements