select
    order_item_id,
    order_id,
    unit_price,
    unit_cost,
    gross_line_value,
    discount,
    line_revenue,
    quantity,
    gross_margin,
    item_refund_amount,
    fulfilled_quantity

from {{ ref('stg_shopify_order_items_v2') }}

where
       unit_price is null
    or unit_cost is null
    or gross_line_value is null
    or discount is null
    or line_revenue is null
    or quantity is null
    or gross_margin is null
    or item_refund_amount is null
    or fulfilled_quantity is null

    or abs(
        gross_line_value - (unit_price * quantity)
    ) > 0.01

    or abs(
        line_revenue - (gross_line_value - discount)
    ) > 0.01

    or abs(
        gross_margin - (line_revenue - (unit_cost * quantity))
    ) > 0.01

    or item_refund_amount < 0
    or item_refund_amount > line_revenue + 0.01

    or quantity <= 0
    or fulfilled_quantity < 0
    or fulfilled_quantity > quantity