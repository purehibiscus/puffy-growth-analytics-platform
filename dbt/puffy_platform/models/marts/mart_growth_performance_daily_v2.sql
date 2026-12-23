with orders as (

    select *
    from {{ ref('fct_orders_v2') }}

),

daily_growth as (

    select
        order_date,
        currency,
        traffic_source,
        traffic_medium,
        campaign,
        shipping_country,
        device_category,

        count(*) as total_orders,

        countif(
            financial_status in ('paid', 'partially_refunded')
        ) as eligible_orders,

        countif(financial_status = 'pending') as pending_orders,
        countif(financial_status = 'voided') as voided_orders,
        countif(financial_status = 'refunded') as refunded_orders,
        countif(
            financial_status = 'partially_refunded'
        ) as partially_refunded_orders,

        countif(order_status = 'cancelled') as cancelled_orders,

        sum(units_ordered) as units_ordered,
        sum(units_fulfilled) as units_fulfilled,

        sum(net_revenue) as recorded_net_revenue,

        sum(
            case
                when financial_status in ('paid', 'partially_refunded')
                    then net_revenue
                else 0
            end
        ) as eligible_net_revenue,

        sum(amount_captured) as total_amount_captured,
        sum(amount_outstanding) as total_amount_outstanding,

        sum(discount) as total_discounts,
        sum(refund_amount) as total_recorded_refunds,
        sum(shipping) as total_shipping,
        sum(tax) as total_tax,

        sum(item_revenue) as item_revenue,
        sum(item_gross_margin) as item_gross_margin,

        sum(item_net_revenue_after_refunds)
            as item_net_revenue_after_refunds,

        sum(item_gross_margin_after_refunds)
            as item_gross_margin_after_refunds

    from orders

    group by
        order_date,
        currency,
        traffic_source,
        traffic_medium,
        campaign,
        shipping_country,
        device_category

)

select
    *,

    safe_divide(
        eligible_net_revenue,
        eligible_orders
    ) as eligible_revenue_per_order,

    safe_divide(
        item_gross_margin,
        item_revenue
    ) as item_gross_margin_rate,

    safe_divide(
        item_gross_margin_after_refunds,
        item_net_revenue_after_refunds
    ) as item_gross_margin_after_refunds_rate

from daily_growth