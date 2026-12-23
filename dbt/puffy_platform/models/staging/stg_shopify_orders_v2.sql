
with source as (

    select *
    from {{ source('puffy_raw', 'shopify_orders_v2') }}

),

renamed as (

    select
        cast(order_id as string) as order_id,
        cast(customer_id as string) as customer_id,

        safe_cast(order_timestamp as timestamp) as order_timestamp,
        lower(trim(order_status)) as order_status,
        lower(trim(financial_status)) as financial_status,
        lower(trim(fulfillment_status)) as fulfillment_status,

        safe_cast(payment_captured_at as timestamp) as payment_captured_at,
        safe_cast(cancelled_at as timestamp) as cancelled_at,
        safe_cast(fulfilled_at as timestamp) as fulfilled_at,
        safe_cast(delivered_at as timestamp) as delivered_at,
        safe_cast(refund_processed_at as timestamp) as refund_processed_at,

        safe_cast(item_count as int64) as item_count,
        safe_cast(total_quantity as int64) as total_quantity,

        safe_cast(subtotal as numeric) as subtotal,
        safe_cast(discount as numeric) as discount,
        safe_cast(shipping as numeric) as shipping,
        safe_cast(tax as numeric) as tax,
        safe_cast(gross_order_value as numeric) as gross_order_value,
        safe_cast(amount_captured as numeric) as amount_captured,
        safe_cast(item_refund_amount as numeric) as item_refund_amount,
        safe_cast(shipping_refund_amount as numeric) as shipping_refund_amount,
        safe_cast(tax_refund_amount as numeric) as tax_refund_amount,
        safe_cast(refund_amount as numeric) as refund_amount,
        safe_cast(net_revenue as numeric) as net_revenue,
        safe_cast(amount_outstanding as numeric) as amount_outstanding,

        upper(trim(currency)) as currency,
        lower(trim(payment_method)) as payment_method,

        case upper(trim(shipping_country))
            when 'AUSTRALIA' then 'AU'
            when 'CANADA' then 'CA'
            when 'UK' then 'GB'
            when 'UNITED KINGDOM' then 'GB'
            when 'US' then 'US'
            when 'UNITED STATES' then 'US'
            else upper(trim(shipping_country))
        end as shipping_country,
        lower(trim(device_category)) as device_category,
        landing_page,
        lower(trim(traffic_source)) as traffic_source,
        lower(trim(traffic_medium)) as traffic_medium,
        campaign,
        coupon_code,
        lower(trim(shipping_method)) as shipping_method

    from source

)

select * from renamed
