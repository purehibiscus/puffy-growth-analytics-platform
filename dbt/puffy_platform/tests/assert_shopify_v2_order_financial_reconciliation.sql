with item_totals as (

    select
        order_id,
        count(*) as calculated_item_count,
        sum(quantity) as calculated_total_quantity,
        sum(gross_line_value) as calculated_subtotal,
        sum(discount) as calculated_discount,
        sum(item_refund_amount) as calculated_item_refund_amount

    from {{ ref('stg_shopify_order_items_v2') }}
    group by order_id

),

reconciled as (

    select
        o.*,
        i.calculated_item_count,
        i.calculated_total_quantity,
        i.calculated_subtotal,
        i.calculated_discount,
        i.calculated_item_refund_amount

    from {{ ref('stg_shopify_orders_v2') }} o
    left join item_totals i
        on o.order_id = i.order_id

)

select *
from reconciled

where
       calculated_item_count is null
    or item_count != calculated_item_count
    or total_quantity != calculated_total_quantity

    or abs(subtotal - calculated_subtotal) > 0.01
    or abs(discount - calculated_discount) > 0.01
    or abs(item_refund_amount - calculated_item_refund_amount) > 0.01

    or abs(
        gross_order_value - (subtotal - discount + shipping + tax)
    ) > 0.01

    or abs(
        refund_amount - (
            item_refund_amount
            + shipping_refund_amount
            + tax_refund_amount
        )
    ) > 0.01

    or abs(net_revenue - (amount_captured - refund_amount)) > 0.01

    or abs(
        amount_outstanding -
        case
            when order_status = 'cancelled'
              or financial_status = 'voided'
                then 0
            else gross_order_value - amount_captured
        end
    ) > 0.01