
with orders as (

    select *
    from {{ ref('stg_shopify_orders_v2') }}

),

order_item_metrics as (

    select
        order_id,
        count(*) as order_item_count,
        sum(quantity) as units_ordered,
        sum(fulfilled_quantity) as units_fulfilled,
        sum(line_revenue) as item_revenue,
        sum(gross_margin) as item_gross_margin,
        sum(item_refund_amount) as item_refund_amount,

        sum(item_net_revenue_after_refunds)
            as item_net_revenue_after_refunds,

        sum(item_gross_margin_after_refunds)
            as item_gross_margin_after_refunds

    from {{ ref('int_order_items_enriched_v2') }}
    group by order_id

)

select
    o.order_id,
    o.customer_id,
    o.order_timestamp,
    date(o.order_timestamp) as order_date,

    o.order_status,
    o.financial_status,
    o.fulfillment_status,

    o.payment_captured_at,
    o.cancelled_at,
    o.fulfilled_at,
    o.delivered_at,
    o.refund_processed_at,

    o.currency,
    o.subtotal,
    o.discount,
    o.shipping,
    o.tax,
    o.gross_order_value,
    o.amount_captured,
    o.item_refund_amount,
    o.shipping_refund_amount,
    o.tax_refund_amount,
    o.refund_amount,
    o.net_revenue,
    o.amount_outstanding,

    o.payment_method,
    o.shipping_country,
    o.device_category,
    o.landing_page,
    o.traffic_source,
    o.traffic_medium,
    o.campaign,
    o.coupon_code,
    o.shipping_method,

    coalesce(i.order_item_count, 0) as order_item_count,
    coalesce(i.units_ordered, 0) as units_ordered,
    coalesce(i.units_fulfilled, 0) as units_fulfilled,
    coalesce(i.item_revenue, 0) as item_revenue,
    coalesce(i.item_gross_margin, 0) as item_gross_margin,

    coalesce(i.item_refund_amount, 0)
        as item_refund_amount_from_items,

    coalesce(i.item_net_revenue_after_refunds, 0)
        as item_net_revenue_after_refunds,

    coalesce(i.item_gross_margin_after_refunds, 0)
        as item_gross_margin_after_refunds

from orders o

left join order_item_metrics i
    on o.order_id = i.order_id
