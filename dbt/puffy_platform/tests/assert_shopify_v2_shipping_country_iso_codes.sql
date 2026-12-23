select
    order_id,
    shipping_country
from {{ ref('fct_orders_v2') }}
where
    shipping_country is null
    or trim(shipping_country) = ''
    or shipping_country not in ('AU', 'CA', 'GB', 'US')