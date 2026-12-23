select
    order_id,
    order_status,
    financial_status,
    fulfillment_status,
    order_timestamp,
    payment_captured_at,
    cancelled_at,
    fulfilled_at,
    delivered_at,
    refund_processed_at

from {{ ref('stg_shopify_orders_v2') }}

where
       order_timestamp is null

    or (
        financial_status in ('paid', 'partially_refunded', 'refunded')
        and payment_captured_at is null
    )

    or (
        financial_status in ('pending', 'voided')
        and payment_captured_at is not null
    )

    or (
        payment_captured_at is not null
        and payment_captured_at < order_timestamp
    )

    or (
        order_status = 'cancelled'
        and cancelled_at is null
    )

    or (
        cancelled_at is not null
        and cancelled_at < order_timestamp
    )

    or (
        fulfillment_status = 'partial'
        and fulfilled_at is null
    )

    or (
        fulfillment_status = 'fulfilled'
        and (fulfilled_at is null or delivered_at is null)
    )

    or (
        fulfillment_status in ('unfulfilled', 'cancelled')
        and fulfilled_at is not null
    )

    or (
        delivered_at is not null
        and fulfilled_at is null
    )

    or (
        fulfilled_at is not null
        and fulfilled_at < order_timestamp
    )

    or (
        delivered_at is not null
        and delivered_at < fulfilled_at
    )

    or (
        refund_amount > 0
        and refund_processed_at is null
    )

    or (
        refund_processed_at is not null
        and refund_processed_at < order_timestamp
    )

    or (
        refund_processed_at is not null
        and payment_captured_at is not null
        and refund_processed_at < payment_captured_at
    )

    or (
        financial_status = 'refunded'
        and refund_processed_at is null
    )