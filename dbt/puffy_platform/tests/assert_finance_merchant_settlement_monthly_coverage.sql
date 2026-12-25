with expected_months as (

    select
        format_date('%Y-%m', month_date) as period
    from unnest(
        generate_date_array(
            date '2026-01-01',
            date '2026-12-01',
            interval 1 month
        )
    ) as month_date

),

actual_settlements as (

    select
        period,
        count(*) as settlement_count
    from {{ ref('stg_finance__gl_journal_entries') }}
    where
        source_system = 'synthetic_merchant_settlement'
        and status = 'posted'
    group by period

)

select
    em.period,
    coalesce(a.settlement_count, 0) as settlement_count
from expected_months em
left join actual_settlements a
    on em.period = a.period
where coalesce(a.settlement_count, 0) != 1