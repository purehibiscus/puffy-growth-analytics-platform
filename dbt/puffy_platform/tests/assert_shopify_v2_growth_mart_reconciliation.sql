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

        sum(net_revenue) as expected_recorded_net_revenue,

        sum(
            case
                when financial_status in ('paid', 'partially_refunded')
                    then net_revenue
                else 0
            end
        ) as expected_eligible_net_revenue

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
    coalesce(e.currency, a.currency) as currency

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
    or e.expected_total_orders != a.total_orders
    or e.expected_eligible_orders != a.eligible_orders
    or abs(e.expected_recorded_net_revenue - a.recorded_net_revenue) > 0.01
    or abs(e.expected_eligible_net_revenue - a.eligible_net_revenue) > 0.01