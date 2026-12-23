with expected as (

    select
        order_date,
        currency,
        traffic_source,
        traffic_medium,
        campaign,
        shipping_country,
        device_category,

        count(*) as expected_total_orders,

        countif(
            financial_status in ('paid', 'partially_refunded')
        ) as expected_eligible_orders,

        countif(financial_status = 'pending') as expected_pending_orders,
        countif(financial_status = 'voided') as expected_voided_orders,
        countif(financial_status = 'refunded') as expected_refunded_orders,

        countif(
            financial_status = 'partially_refunded'
        ) as expected_partially_refunded_orders,

        countif(order_status = 'cancelled') as expected_cancelled_orders,

        sum(units_ordered) as expected_units_ordered,
        sum(units_fulfilled) as expected_units_fulfilled,

        sum(net_revenue) as expected_recorded_net_revenue,

        sum(
            case
                when financial_status in ('paid', 'partially_refunded')
                    then net_revenue
                else 0
            end
        ) as expected_eligible_net_revenue,

        sum(amount_captured) as expected_total_amount_captured,
        sum(amount_outstanding) as expected_total_amount_outstanding,

        sum(discount) as expected_total_discounts,
        sum(refund_amount) as expected_total_recorded_refunds,
        sum(shipping) as expected_total_shipping,
        sum(tax) as expected_total_tax,

        sum(item_revenue) as expected_item_revenue,
        sum(item_gross_margin) as expected_item_gross_margin
        ,

        sum(item_net_revenue_after_refunds)
            as expected_item_net_revenue_after_refunds,

        sum(item_gross_margin_after_refunds)
            as expected_item_gross_margin_after_refunds

    from {{ ref('fct_orders_v2') }}

    group by
        order_date,
        currency,
        traffic_source,
        traffic_medium,
        campaign,
        shipping_country,
        device_category

),

actual as (

    select *
    from {{ ref('mart_growth_performance_daily_v2') }}

)

select
    coalesce(e.order_date, a.order_date) as order_date,
    coalesce(e.currency, a.currency) as currency,
    coalesce(e.traffic_source, a.traffic_source) as traffic_source,
    coalesce(e.traffic_medium, a.traffic_medium) as traffic_medium,
    coalesce(e.campaign, a.campaign) as campaign,
    coalesce(e.shipping_country, a.shipping_country) as shipping_country,
    coalesce(e.device_category, a.device_category) as device_category

from expected e

full outer join actual a
    on e.order_date = a.order_date
    and e.currency = a.currency
    and e.traffic_source is not distinct from a.traffic_source
    and e.traffic_medium is not distinct from a.traffic_medium
    and e.campaign is not distinct from a.campaign
    and e.shipping_country is not distinct from a.shipping_country
    and e.device_category is not distinct from a.device_category

where
       e.order_date is null
    or a.order_date is null

    or e.expected_total_orders is distinct from a.total_orders
    or e.expected_eligible_orders is distinct from a.eligible_orders

    or e.expected_pending_orders is distinct from a.pending_orders
    or e.expected_voided_orders is distinct from a.voided_orders
    or e.expected_refunded_orders is distinct from a.refunded_orders
    or e.expected_partially_refunded_orders is distinct from a.partially_refunded_orders
    or e.expected_cancelled_orders is distinct from a.cancelled_orders

    or e.expected_units_ordered is distinct from a.units_ordered
    or e.expected_units_fulfilled is distinct from a.units_fulfilled

    or e.expected_recorded_net_revenue is distinct from a.recorded_net_revenue
    or e.expected_eligible_net_revenue is distinct from a.eligible_net_revenue

    or e.expected_total_amount_captured is distinct from a.total_amount_captured
    or e.expected_total_amount_outstanding is distinct from a.total_amount_outstanding

    or e.expected_total_discounts is distinct from a.total_discounts
    or e.expected_total_recorded_refunds is distinct from a.total_recorded_refunds
    or e.expected_total_shipping is distinct from a.total_shipping
    or e.expected_total_tax is distinct from a.total_tax

    or e.expected_item_revenue is distinct from a.item_revenue
    or e.expected_item_gross_margin is distinct from a.item_gross_margin

    or e.expected_item_net_revenue_after_refunds
        is distinct from a.item_net_revenue_after_refunds

    or e.expected_item_gross_margin_after_refunds
        is distinct from a.item_gross_margin_after_refunds

    or safe_divide(
        e.expected_eligible_net_revenue,
        e.expected_eligible_orders
    ) is distinct from a.eligible_revenue_per_order

    or safe_divide(
        e.expected_item_gross_margin,
        e.expected_item_revenue
    ) is distinct from a.item_gross_margin_rate

    or safe_divide(
        e.expected_item_gross_margin_after_refunds,
        e.expected_item_net_revenue_after_refunds
    ) is distinct from a.item_gross_margin_after_refunds_rate