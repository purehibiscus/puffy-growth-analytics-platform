select
    order_item_id,
    order_id,
    gross_line_value,
    discount,
    line_revenue,
    unit_cost,
    quantity,
    gross_margin,
    item_refund_amount,
    fulfilled_quantity

from {{ ref('stg_shopify_order_items_v2') }}

where
       abs(line_revenue - (gross_line_value - discount)) > 0.01

    or abs(gross_margin - (line_revenue - (unit_cost * quantity))) > 0.01

    or item_refund_amount < 0
    or item_refund_amount > line_revenue + 0.01

    or fulfilled_quantity < 0
    or fulfilled_quantity > quantity