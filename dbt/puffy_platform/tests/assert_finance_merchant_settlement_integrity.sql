with settlement_lines as (

    select
        je.journal_entry_id,
        je.period,
        je.status,
        count(*) as line_count,

        countif(jl.account_code = '1000') as operating_cash_lines,
        countif(jl.account_code = '1010') as merchant_clearing_lines,

        sum(jl.debit) as total_debits,
        sum(jl.credit) as total_credits,

        sum(case
            when jl.account_code = '1000' then jl.debit
            else 0
        end) as operating_cash_debit,

        sum(case
            when jl.account_code = '1000' then jl.credit
            else 0
        end) as operating_cash_credit,

        sum(case
            when jl.account_code = '1010' then jl.debit
            else 0
        end) as merchant_clearing_debit,

        sum(case
            when jl.account_code = '1010' then jl.credit
            else 0
        end) as merchant_clearing_credit

    from {{ ref('stg_finance__gl_journal_entries') }} je

    inner join {{ ref('stg_finance__gl_journal_lines') }} jl
        on je.journal_entry_id = jl.journal_entry_id

    where je.source_system = 'synthetic_merchant_settlement'

    group by
        je.journal_entry_id,
        je.period,
        je.status

)

select *
from settlement_lines
where
    status != 'posted'
    or line_count != 2
    or operating_cash_lines != 1
    or merchant_clearing_lines != 1
    or abs(total_debits - total_credits) > 0.01
    or operating_cash_debit <= 0
    or operating_cash_credit != 0
    or merchant_clearing_debit != 0
    or merchant_clearing_credit <= 0
    or abs(operating_cash_debit - merchant_clearing_credit) > 0.01