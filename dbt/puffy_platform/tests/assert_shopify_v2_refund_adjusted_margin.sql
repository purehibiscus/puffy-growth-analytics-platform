
with item_checks as (

    select
        order_item_id,
        order_id,
        line_revenue,
        item_refund_amount,
        unit_cost,
        quantity,
        item_net_revenue_after_refunds,
        item_gross_margin_after_refunds,
        item_gross_margin_after_refunds_rate

    from {{ ref('int_order_items_enriched_v2') }}

),

item_failures as (

    select
        'ITEM_CALCULATION' as failure_type,
        order_id,
        order_item_id as record_id

    from item_checks

    where
           item_net_revenue_after_refunds is null
        or item_gross_margin_after_refunds is null

        or abs(
            item_net_revenue_after_refunds
            - (line_revenue - item_refund_amount)
        ) > 0.01

        or abs(
            item_gross_margin_after_refunds
            - (
                line_revenue
                - item_refund_amount
                - (unit_cost * quantity)
            )
        ) > 0.01

        or (
            item_net_revenue_after_refunds = 0
            and item_gross_margin_after_refunds_rate is not null
        )

        or (
            item_net_revenue_after_refunds != 0
            and (
                item_gross_margin_after_refunds_rate is null
                or abs(
                    item_gross_margin_after_refunds_rate
                    - safe_divide(
                        item_gross_margin_after_refunds,
                        item_net_revenue_after_refunds
                    )
                ) > 0.000001
            )
        )

),

expected_order_metrics as (

    select
        order_id,
        sum(item_net_revenue_after_refunds)
            as expected_item_net_revenue_after_refunds,
        sum(item_gross_margin_after_refunds)
            as expected_item_gross_margin_after_refunds

    from {{ ref('int_order_items_enriched_v2') }}
    group by order_id

),


order_failures as (

    select
        'ORDER_AGGREGATION' as failure_type,
        coalesce(e.order_id, f.order_id) as order_id,
        coalesce(e.order_id, f.order_id) as record_id

    from expected_order_metrics e

    full outer join {{ ref('fct_orders_v2') }} f
        on e.order_id = f.order_id

    where
           e.order_id is null
        or f.order_id is null

        or f.item_net_revenue_after_refunds is null
        or f.item_gross_margin_after_refunds is null

        or abs(
            f.item_net_revenue_after_refunds
            - e.expected_item_net_revenue_after_refunds
        ) > 0.01

        or abs(
            f.item_gross_margin_after_refunds
            - e.expected_item_gross_margin_after_refunds
        ) > 0.01

)

select * from item_failures

union all

select * from order_failures
