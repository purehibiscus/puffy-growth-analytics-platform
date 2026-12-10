select
    order_date,
    currency,
    traffic_source,
    traffic_medium,
    campaign,
    shipping_country,
    device_category,
    count(*) as row_count

from {{ ref('mart_growth_performance_daily_v2') }}

group by
    order_date,
    currency,
    traffic_source,
    traffic_medium,
    campaign,
    shipping_country,
    device_category

having count(*) > 1