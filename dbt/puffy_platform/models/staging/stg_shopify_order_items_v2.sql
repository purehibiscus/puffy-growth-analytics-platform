
with source as (

    select *
    from {{ source('puffy_raw', 'shopify_order_items_v2') }}

),

renamed as (

    select
        cast(order_item_id as string) as order_item_id,
        cast(order_id as string) as order_id,
        cast(product_id as string) as product_id,

        trim(product_name) as product_name,
        trim(category) as category,

        safe_cast(quantity as int64) as quantity,
        safe_cast(fulfilled_quantity as int64) as fulfilled_quantity,

        safe_cast(unit_price as numeric) as unit_price,
        safe_cast(unit_cost as numeric) as unit_cost,
        safe_cast(gross_line_value as numeric) as gross_line_value,
        safe_cast(discount as numeric) as discount,
        safe_cast(line_revenue as numeric) as line_revenue,
        safe_cast(gross_margin as numeric) as gross_margin,
        safe_cast(item_refund_amount as numeric) as item_refund_amount

    from source

)

select * from renamed
