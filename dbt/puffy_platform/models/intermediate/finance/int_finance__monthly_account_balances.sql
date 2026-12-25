with journal_entries as (

    select
        journal_entry_id,
        period,
        status
    from {{ ref('stg_finance__gl_journal_entries') }}

),

journal_lines as (

    select
        journal_entry_id,
        account_code,
        account_name,
        debit,
        credit,
        currency
    from {{ ref('stg_finance__gl_journal_lines') }}

),

account_balances as (

    select
        je.period,
        jl.currency,
        jl.account_code,
        jl.account_name,
        sum(jl.debit) as total_debits,
        sum(jl.credit) as total_credits,
        sum(jl.debit - jl.credit) as net_debit_balance,
        sum(jl.credit - jl.debit) as net_credit_balance

    from journal_entries je

    inner join journal_lines jl
        on je.journal_entry_id = jl.journal_entry_id

    where je.status = 'posted'

    group by
        je.period,
        jl.currency,
        jl.account_code,
        jl.account_name

)

select *
from account_balances