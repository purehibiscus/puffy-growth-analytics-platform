with fulfillment_totals as (

    select
        order_id,
        sum(quantity) as total_quantity,
        sum(fulfilled_quantity) as total_fulfilled_quantity

    from {{ ref('stg_shopify_order_items_v2') }}
    group by order_id

)

select
    o.order_id,
    o.fulfillment_status,
    f.total_quantity,
    f.total_fulfilled_quantity

from {{ ref('stg_shopify_orders_v2') }} o

left join fulfillment_totals f
    on o.order_id = f.order_id

where
       f.order_id is null

    or (
        o.fulfillment_status in ('unfulfilled', 'cancelled')
        and f.total_fulfilled_quantity != 0
    )

    or (
        o.fulfillment_status = 'partial'
        and (
            f.total_fulfilled_quantity <= 0
            or f.total_fulfilled_quantity >= f.total_quantity
        )
    )

    or (
        o.fulfillment_status = 'fulfilled'
                and f.total_fulfilled_quantity != f.total_quantity
    )