
from collections import Counter
from datetime import datetime
from decimal import Decimal
import random

import pytest

from scripts import generate_shopify_v2 as gen


# ---------------------------------------------------------
# MONEY AND FORMATTING
# ---------------------------------------------------------

def test_money_uses_half_up_rounding():
    assert gen.money(Decimal("10.125")) == Decimal("10.13")
    assert gen.money(Decimal("10.124")) == Decimal("10.12")


def test_decimal_value_handles_missing_values():
    assert gen.decimal_value(None) == Decimal("0")
    assert gen.decimal_value("") == Decimal("0")
    assert gen.decimal_value("12.50") == Decimal("12.50")


def test_format_money_always_returns_two_decimal_places():
    assert gen.format_money(Decimal("12")) == "12.00"


def test_format_timestamp_handles_none():
    assert gen.format_timestamp(None) == ""


# ---------------------------------------------------------
# DISTRIBUTION GENERATORS
# ---------------------------------------------------------

def test_basket_size_distribution_is_exact():
    baskets = gen.build_basket_sizes(
        gen.DEFAULT_ORDERS, random.Random(42)
    )

    assert len(baskets) == 30_000
    assert Counter(baskets) == gen.BASKET_COUNTS


def test_basket_generator_rejects_invalid_order_count():
    with pytest.raises(ValueError):
        gen.build_basket_sizes(29_999, random.Random(42))


def test_scenario_distribution_is_exact():
    scenarios = gen.build_scenarios(
        gen.DEFAULT_ORDERS, random.Random(42)
    )

    assert len(scenarios) == 30_000
    assert Counter(scenarios) == gen.SCENARIO_COUNTS


def test_scenario_generator_rejects_invalid_order_count():
    with pytest.raises(ValueError):
        gen.build_scenarios(100, random.Random(42))


# ---------------------------------------------------------
# COUPON ALLOCATION
# ---------------------------------------------------------

@pytest.fixture
def basket_sizes():
    return gen.build_basket_sizes(
        gen.DEFAULT_ORDERS, random.Random(42)
    )


def test_coupon_distribution_is_exact(basket_sizes):
    coupons = gen.build_coupons(
        basket_sizes, random.Random(42)
    )

    assert len(coupons) == 30_000
    assert Counter(coupons) == gen.COUPON_COUNTS


def test_bundle20_only_applies_to_multi_line_baskets(basket_sizes):
    coupons = gen.build_coupons(
        basket_sizes, random.Random(42)
    )

    for size, coupon in zip(basket_sizes, coupons):
        if coupon == "BUNDLE20":
            assert size >= 2


def test_single_line_baskets_never_receive_bundle20(basket_sizes):
    coupons = gen.build_coupons(
        basket_sizes, random.Random(42)
    )

    assert all(
        coupon != "BUNDLE20"
        for size, coupon in zip(basket_sizes, coupons)
        if size == 1
    )


def test_coupon_generator_rejects_wrong_order_count():
    with pytest.raises(ValueError):
        gen.build_coupons([1, 2, 3], random.Random(42))


def test_coupon_allocation_is_reproducible(basket_sizes):
    first = gen.build_coupons(
        basket_sizes, random.Random(42)
    )
    second = gen.build_coupons(
        basket_sizes, random.Random(42)
    )

    assert first == second


# ---------------------------------------------------------
# PRODUCT SELECTION
# ---------------------------------------------------------

@pytest.fixture
def product_inputs():
    products = [
        {
            "product_id": f"P{i}",
            "product_name": f"Product {i}",
            "category": category,
            "price": "50.00",
            "cost": "20.00",
        }
        for category in ("Electronics", "Clothing")
        for i in range(1, 11)
    ]

    return {
        "products_by_category": {
            "Electronics": products[:10],
            "Clothing": products[10:],
        },
        "categories": ["Electronics", "Clothing"],
        "category_weights": [60, 40],
    }


def test_product_selection_returns_requested_line_count(product_inputs):
    selected = gen.choose_products(
        product_inputs, 4, random.Random(42)
    )

    assert len(selected) == 4


def test_product_selection_has_no_duplicate_products(product_inputs):
    selected = gen.choose_products(
        product_inputs, 4, random.Random(42)
    )

    product_ids = [p["product_id"] for p in selected]

    assert len(product_ids) == len(set(product_ids))


def test_product_selection_rejects_insufficient_products():
    inputs = {
        "products_by_category": {"A": [{"product_id": "P1"}]},
        "categories": ["A"],
        "category_weights": [1],
    }

    with pytest.raises(ValueError, match="unique products"):
        gen.choose_products(inputs, 2, random.Random(42))


# ---------------------------------------------------------
# FULFILLMENT ALLOCATION
# ---------------------------------------------------------

def make_items():
    return [
        {"quantity": 2, "fulfilled_quantity": 0},
        {"quantity": 2, "fulfilled_quantity": 0},
    ]


def test_unfulfilled_orders_have_zero_fulfilled_quantity():
    items = make_items()

    gen.allocate_fulfilled_quantities(
        items, "unfulfilled", random.Random(42)
    )

    assert all(i["fulfilled_quantity"] == 0 for i in items)


def test_cancelled_orders_have_zero_fulfilled_quantity():
    items = make_items()

    gen.allocate_fulfilled_quantities(
        items, "cancelled", random.Random(42)
    )

    assert all(i["fulfilled_quantity"] == 0 for i in items)


def test_fully_fulfilled_orders_match_ordered_quantity():
    items = make_items()

    gen.allocate_fulfilled_quantities(
        items, "fulfilled", random.Random(42)
    )

    assert all(
        i["fulfilled_quantity"] == i["quantity"]
        for i in items
    )


def test_partial_fulfillment_is_strictly_between_zero_and_total():
    items = make_items()

    gen.allocate_fulfilled_quantities(
        items, "partial", random.Random(42)
    )

    fulfilled = sum(i["fulfilled_quantity"] for i in items)
    ordered = sum(i["quantity"] for i in items)

    assert 0 < fulfilled < ordered
    assert all(
        0 <= i["fulfilled_quantity"] <= i["quantity"]
        for i in items
    )


def test_partial_fulfillment_rejects_single_unit():
    items = [{"quantity": 1, "fulfilled_quantity": 0}]

    with pytest.raises(ValueError, match="at least two units"):
        gen.allocate_fulfilled_quantities(
            items, "partial", random.Random(42)
        )


# ---------------------------------------------------------
# ORDER GENERATION FIXTURES
# ---------------------------------------------------------

@pytest.fixture
def order_inputs():
    return {
        "tax_rates": [Decimal("0.08")],
        "shipping_by_method": {
            "standard": [Decimal("5.00")],
            "express": [Decimal("12.00")],
        },
    }


@pytest.fixture
def customer():
    return {"customer_id": "CUS-001"}


@pytest.fixture
def dimension():
    return {
        "payment_method": "card",
        "shipping_country": "US",
        "device_category": "desktop",
        "landing_page": "/home",
        "traffic_source": "google",
        "traffic_medium": "cpc",
        "campaign": "summer",
        "shipping_method": "standard",
    }


@pytest.fixture
def products():
    return [
        {
            "product_id": "P001",
            "product_name": "Product One",
            "category": "Electronics",
            "price": "100.00",
            "cost": "40.00",
        },
        {
            "product_id": "P002",
            "product_name": "Product Two",
            "category": "Clothing",
            "price": "50.00",
            "cost": "20.00",
        },
    ]


def create_order(
    scenario,
    order_inputs,
    customer,
    dimension,
    products,
    basket_size=1,
    coupon="NONE",
    seed=42,
):
    return gen.generate_order(
        order_number=1,
        customer=customer,
        dimension=dimension,
        products=products[:basket_size],
        basket_size=basket_size,
        coupon=coupon,
        scenario=scenario,
        inputs=order_inputs,
        rng=random.Random(seed),
        order_timestamp=datetime(2026, 7, 1, 12, 0, 0),
    )


# ---------------------------------------------------------
# FINANCIAL RECONCILIATION
# ---------------------------------------------------------

def test_order_subtotal_matches_line_items(
    order_inputs, customer, dimension, products
):
    order, items = create_order(
        "paid_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
    )

    expected = sum(
        Decimal(i["gross_line_value"]) for i in items
    )

    assert Decimal(order["subtotal"]) == expected


def test_order_discount_matches_line_discounts(
    order_inputs, customer, dimension, products
):
    order, items = create_order(
        "paid_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
        coupon="WELCOME10",
    )

    expected = sum(
        Decimal(i["discount"]) for i in items
    )

    assert Decimal(order["discount"]) == expected


def test_bundle20_discount_is_twenty_percent(
    order_inputs, customer, dimension, products
):
    order, items = create_order(
        "paid_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
        basket_size=2,
        coupon="BUNDLE20",
    )

    assert Decimal(order["discount"]) == Decimal("30.00")


def test_gross_order_value_reconciles(
    order_inputs, customer, dimension, products
):
    order, _ = create_order(
        "paid_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
    )

    expected = (
        Decimal(order["subtotal"])
        - Decimal(order["discount"])
        + Decimal(order["shipping"])
        + Decimal(order["tax"])
    )

    assert Decimal(order["gross_order_value"]) == expected


def test_free_shipping_is_zero(
    order_inputs, customer, dimension, products
):
    dimension["shipping_method"] = "free_shipping"

    order, _ = create_order(
        "paid_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
    )

    assert Decimal(order["shipping"]) == Decimal("0.00")


# ---------------------------------------------------------
# REFUND SCENARIOS
# ---------------------------------------------------------

def test_partially_refunded_order_has_positive_refund(
    order_inputs, customer, dimension, products
):
    order, items = create_order(
        "partially_refunded",
        order_inputs,
        customer,
        dimension,
        products,
    )

    assert Decimal(order["refund_amount"]) > 0
    assert Decimal(order["refund_amount"]) < Decimal(
        order["amount_captured"]
    )
    assert any(
        Decimal(i["item_refund_amount"]) > 0 for i in items
    )


def test_fully_refunded_order_has_zero_net_revenue(
    order_inputs, customer, dimension, products
):
    order, _ = create_order(
        "refunded_after_fulfillment",
        order_inputs,
        customer,
        dimension,
        products,
    )

    assert Decimal(order["refund_amount"]) == Decimal(
        order["amount_captured"]
    )
    assert Decimal(order["net_revenue"]) == Decimal("0.00")


def test_cancelled_after_capture_is_fully_refunded(
    order_inputs, customer, dimension, products
):
    order, _ = create_order(
        "cancelled_after_capture",
        order_inputs,
        customer,
        dimension,
        products,
    )

    assert order["order_status"] == "cancelled"
    assert Decimal(order["refund_amount"]) == Decimal(
        order["amount_captured"]
    )
    assert Decimal(order["net_revenue"]) == Decimal("0.00")


def test_cancelled_before_capture_has_no_payment(
    order_inputs, customer, dimension, products
):
    order, _ = create_order(
        "cancelled_before_capture",
        order_inputs,
        customer,
        dimension,
        products,
    )

    assert order["payment_captured_at"] == ""
    assert Decimal(order["amount_captured"]) == Decimal("0.00")
    assert Decimal(order["refund_amount"]) == Decimal("0.00")


def test_net_revenue_always_reconciles(
    order_inputs, customer, dimension, products
):
    for scenario in gen.SCENARIO_COUNTS:
        order, _ = create_order(
            scenario,
            order_inputs,
            customer,
            dimension,
            products,
        )

        expected = (
            Decimal(order["amount_captured"])
            - Decimal(order["refund_amount"])
        )

        assert Decimal(order["net_revenue"]) == expected


# ---------------------------------------------------------
# TIMESTAMP VALIDATION
# ---------------------------------------------------------

def test_fulfilled_order_has_consistent_timestamps(
    order_inputs, customer, dimension, products
):
    order, _ = create_order(
        "paid_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
    )

    captured = datetime.strptime(
        order["payment_captured_at"], "%Y-%m-%d %H:%M:%S"
    )
    fulfilled = datetime.strptime(
        order["fulfilled_at"], "%Y-%m-%d %H:%M:%S"
    )
    delivered = datetime.strptime(
        order["delivered_at"], "%Y-%m-%d %H:%M:%S"
    )

    assert captured >= datetime(2026, 7, 1, 12, 0, 0)
    assert fulfilled > captured
    assert delivered > fulfilled


def test_refund_timestamp_follows_delivery(
    order_inputs, customer, dimension, products
):
    order, _ = create_order(
        "refunded_after_fulfillment",
        order_inputs,
        customer,
        dimension,
        products,
    )

    delivered = datetime.strptime(
        order["delivered_at"], "%Y-%m-%d %H:%M:%S"
    )
    refunded = datetime.strptime(
        order["refund_processed_at"], "%Y-%m-%d %H:%M:%S"
    )

    assert refunded > delivered


# ---------------------------------------------------------
# PARTIAL FULFILLMENT SCENARIO
# ---------------------------------------------------------

def test_single_line_partial_fulfillment_has_two_units(
    order_inputs, customer, dimension, products
):
    order, items = create_order(
        "paid_partially_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
        basket_size=1,
    )

    assert items[0]["quantity"] == 2
    assert 0 < items[0]["fulfilled_quantity"] < 2
    assert order["fulfillment_status"] == "partial"

def test_partial_fulfillment_has_fulfillment_timestamp_but_no_delivery(
    order_inputs, customer, dimension, products
):
    order, items = create_order(
        "paid_partially_fulfilled",
        order_inputs,
        customer,
        dimension,
        products,
        basket_size=1,
    )

    captured = datetime.strptime(
        order["payment_captured_at"], "%Y-%m-%d %H:%M:%S"
    )
    fulfilled = datetime.strptime(
        order["fulfilled_at"], "%Y-%m-%d %H:%M:%S"
    )

    assert sum(i["fulfilled_quantity"] for i in items) > 0
    assert fulfilled > captured
    assert order["delivered_at"] == ""
