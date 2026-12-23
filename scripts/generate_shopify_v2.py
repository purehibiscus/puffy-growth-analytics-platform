
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = PROJECT_ROOT / "data" / "synthetic"
DEFAULT_OUTPUT_DIR = SOURCE_DIR / "shopify_v2"

START_DATE = datetime(2026, 6, 1)
DEFAULT_DAYS = 60
DEFAULT_ORDERS = 30_000
DEFAULT_SEED = 42

CENT = Decimal("0.01")
ZERO = Decimal("0.00")

ORDER_COLUMNS = [
    "order_id",
    "customer_id",
    "order_timestamp",
    "order_status",
    "financial_status",
    "fulfillment_status",
    "payment_captured_at",
    "cancelled_at",
    "fulfilled_at",
    "delivered_at",
    "refund_processed_at",
    "item_count",
    "total_quantity",
    "subtotal",
    "discount",
    "shipping",
    "tax",
    "gross_order_value",
    "amount_captured",
    "item_refund_amount",
    "shipping_refund_amount",
    "tax_refund_amount",
    "refund_amount",
    "net_revenue",
    "amount_outstanding",
    "currency",
    "payment_method",
    "shipping_country",
    "device_category",
    "landing_page",
    "traffic_source",
    "traffic_medium",
    "campaign",
    "coupon_code",
    "shipping_method",
]

ITEM_COLUMNS = [
    "order_item_id",
    "order_id",
    "product_id",
    "product_name",
    "category",
    "quantity",
    "fulfilled_quantity",
    "unit_price",
    "unit_cost",
    "gross_line_value",
    "discount",
    "line_revenue",
    "gross_margin",
    "item_refund_amount",
]

DIMENSION_COLUMNS = [
    "payment_method",
    "shipping_country",
    "device_category",
    "landing_page",
    "traffic_source",
    "traffic_medium",
    "campaign",
    "shipping_method",
]

COUPON_RATES = {
    "NONE": Decimal("0.00"),
    "WELCOME10": Decimal("0.10"),
    "SAVE15": Decimal("0.15"),
    "BUNDLE20": Decimal("0.20"),
    "SUMMER25": Decimal("0.25"),
}

COUPON_COUNTS = {
    "NONE": 17_445,
    "WELCOME10": 4_136,
    "SAVE15": 2_945,
    "BUNDLE20": 2_741,
    "SUMMER25": 2_733,
}

BASKET_COUNTS = {
    1: 12_000,
    2: 10_500,
    3: 5_400,
    4: 2_100,
}

SCENARIO_COUNTS = {
    "pending_unfulfilled": 1_500,
    "paid_unfulfilled": 1_500,
    "paid_partially_fulfilled": 1_500,
    "paid_fulfilled": 21_000,
    "cancelled_before_capture": 900,
    "cancelled_after_capture": 600,
    "partially_refunded": 2_100,
    "refunded_after_fulfillment": 900,
}

SCENARIO_STATES = {
    "pending_unfulfilled": ("open", "pending", "unfulfilled"),
    "paid_unfulfilled": ("open", "paid", "unfulfilled"),
    "paid_partially_fulfilled": ("open", "paid", "partial"),
    "paid_fulfilled": ("closed", "paid", "fulfilled"),
    "cancelled_before_capture": ("cancelled", "voided", "cancelled"),
    "cancelled_after_capture": ("cancelled", "refunded", "cancelled"),
    "partially_refunded": ("closed", "partially_refunded", "fulfilled"),
    "refunded_after_fulfillment": ("closed", "refunded", "fulfilled"),
}


def money(value: Decimal | str | int | float) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def decimal_value(value: str | None, default: str = "0") -> Decimal:
    if value is None or value.strip() == "":
        return Decimal(default)
    return Decimal(value.strip())


def format_money(value: Decimal) -> str:
    return f"{money(value):.2f}"


def format_timestamp(value: datetime | None) -> str:
    return value.strftime("%Y-%m-%d %H:%M:%S") if value else ""


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"Required source file not found: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def require_columns(
    rows: list[dict[str, str]],
    required: list[str],
    filename: str,
) -> None:
    if not rows:
        raise ValueError(f"{filename} contains no data rows.")

    missing = sorted(set(required) - set(rows[0].keys()))
    if missing:
        raise ValueError(f"{filename} is missing columns: {missing}")


def build_basket_sizes(order_count: int, rng: random.Random) -> list[int]:
    if order_count != DEFAULT_ORDERS:
        raise ValueError(
            "The agreed exact basket distribution currently requires "
            "30,000 orders. Use --orders 30000."
        )

    baskets = [
        size
        for size, count in BASKET_COUNTS.items()
        for _ in range(count)
    ]
    rng.shuffle(baskets)
    return baskets


def build_scenarios(order_count: int, rng: random.Random) -> list[str]:
    if order_count != DEFAULT_ORDERS:
        raise ValueError(
            "The agreed exact lifecycle distribution currently requires "
            "30,000 orders. Use --orders 30000."
        )

    scenarios = [
        scenario
        for scenario, count in SCENARIO_COUNTS.items()
        for _ in range(count)
    ]
    rng.shuffle(scenarios)
    return scenarios


def build_coupons(
    basket_sizes: list[int],
    rng: random.Random,
) -> list[str]:
    if len(basket_sizes) != DEFAULT_ORDERS:
        raise ValueError("Coupon allocation expects exactly 30,000 orders.")

    coupons = [""] * len(basket_sizes)

    multi_line_indices = [
        index for index, size in enumerate(basket_sizes) if size >= 2
    ]
    if len(multi_line_indices) < COUPON_COUNTS["BUNDLE20"]:
        raise ValueError("Not enough multi-line orders for BUNDLE20.")

    rng.shuffle(multi_line_indices)
    bundle_indices = set(multi_line_indices[:COUPON_COUNTS["BUNDLE20"]])

    for index in bundle_indices:
        coupons[index] = "BUNDLE20"

    remaining_indices = [
        index for index, coupon in enumerate(coupons) if not coupon
    ]
    remaining_coupons = [
        coupon
        for coupon, count in COUPON_COUNTS.items()
        if coupon != "BUNDLE20"
        for _ in range(count)
    ]

    rng.shuffle(remaining_indices)
    rng.shuffle(remaining_coupons)

    if len(remaining_indices) != len(remaining_coupons):
        raise ValueError("Coupon allocation counts do not reconcile.")

    for index, coupon in zip(remaining_indices, remaining_coupons):
        coupons[index] = coupon

    return coupons


def load_inputs() -> dict:
    customers = read_csv(SOURCE_DIR / "customers.csv")
    products = read_csv(SOURCE_DIR / "products.csv")
    source_orders = read_csv(SOURCE_DIR / "shopify_orders.csv")
    source_items = read_csv(SOURCE_DIR / "shopify_order_items.csv")

    require_columns(customers, ["customer_id"], "customers.csv")
    require_columns(
        products,
        ["product_id", "product_name", "category", "price", "cost", "status"],
        "products.csv",
    )
    require_columns(
        source_orders,
        DIMENSION_COLUMNS + [
            "subtotal", "discount", "shipping", "tax"
        ],
        "shopify_orders.csv",
    )
    require_columns(
        source_items,
        ["order_item_id", "product_id", "quantity"],
        "shopify_order_items.csv",
    )

    customers = [
        row for row in customers if row.get("customer_id", "").strip()
    ]

    active_products = [
        row for row in products
        if row.get("status", "").strip().lower() == "active"
    ]

    if not customers:
        raise ValueError("No usable customers found.")
    if not active_products:
        raise ValueError("No active products found.")

    # Use the v1 order records as complete dimension combinations.
    dimension_rows = [
        {column: row.get(column, "") for column in DIMENSION_COLUMNS}
        for row in source_orders
    ]

    # Use observed category sales counts to guide v2 product selection.
    product_by_id = {row["product_id"]: row for row in active_products}
    category_counts = Counter()

    for item in source_items:
        product = product_by_id.get(item.get("product_id", ""))
        if product:
            category_counts[product["category"]] += 1

    products_by_category = defaultdict(list)
    for product in active_products:
        products_by_category[product["category"]].append(product)

    categories = [
        category for category in products_by_category
        if category_counts.get(category, 0) > 0
    ]
    category_weights = [
        category_counts[category] for category in categories
    ]

    # Sample pooled tax rates from v1, excluding invalid denominators.
    tax_rates = []
    for row in source_orders:
        taxable_base = (
            decimal_value(row["subtotal"]) - decimal_value(row["discount"])
        )
        if taxable_base > 0:
            rate = decimal_value(row["tax"]) / taxable_base
            if Decimal("0") <= rate <= Decimal("0.25"):
                tax_rates.append(rate)

    if not tax_rates:
        raise ValueError("No usable source tax rates found.")

    # Positive shipping amounts are sampled by shipping method.
    shipping_by_method = defaultdict(list)
    for row in source_orders:
        method = row.get("shipping_method", "").strip()
        amount = decimal_value(row.get("shipping"))
        if method and amount > 0:
            shipping_by_method[method].append(money(amount))

    for method in ("standard", "express"):
        if not shipping_by_method[method]:
            raise ValueError(
                f"No positive source shipping amounts for {method}."
            )

    return {
        "customers": customers,
        "products_by_category": products_by_category,
        "categories": categories,
        "category_weights": category_weights,
        "dimension_rows": dimension_rows,
        "tax_rates": tax_rates,
        "shipping_by_method": shipping_by_method,
        "active_product_count": len(active_products),
        "source_customer_count": len(customers),
    }


def choose_products(
    inputs: dict,
    line_count: int,
    rng: random.Random,
) -> list[dict[str, str]]:
    selected = []
    selected_ids = set()

    for _ in range(line_count):
        available_categories = []
        available_weights = []

        for category, weight in zip(
            inputs["categories"], inputs["category_weights"]
        ):
            available = [
                product
                for product in inputs["products_by_category"][category]
                if product["product_id"] not in selected_ids
            ]
            if available:
                available_categories.append(category)
                available_weights.append(weight)

        if not available_categories:
            raise ValueError("Unable to select enough unique products.")

        category = rng.choices(
            available_categories, weights=available_weights, k=1
        )[0]

        available_products = [
            product
            for product in inputs["products_by_category"][category]
            if product["product_id"] not in selected_ids
        ]

        product = rng.choice(available_products)
        selected.append(product)
        selected_ids.add(product["product_id"])

    return selected


def allocate_fulfilled_quantities(
    items: list[dict],
    fulfillment_status: str,
    rng: random.Random,
) -> None:
    if fulfillment_status in ("unfulfilled", "cancelled"):
        for item in items:
            item["fulfilled_quantity"] = 0
        return

    if fulfillment_status == "fulfilled":
        for item in items:
            item["fulfilled_quantity"] = item["quantity"]
        return

    total_quantity = sum(item["quantity"] for item in items)
    if total_quantity < 2:
        raise ValueError("Partial fulfillment requires at least two units.")

    target_fulfilled = rng.randint(1, total_quantity - 1)
    remaining = target_fulfilled

    for item in items:
        fulfilled = min(item["quantity"], remaining)
        item["fulfilled_quantity"] = fulfilled
        remaining -= fulfilled


def generate_order(
    order_number: int,
    customer: dict[str, str],
    dimension: dict[str, str],
    products: list[dict[str, str]],
    basket_size: int,
    coupon: str,
    scenario: str,
    inputs: dict,
    rng: random.Random,
    order_timestamp: datetime,
) -> tuple[dict, list[dict]]:
    order_id = f"ORD-V2-{order_number:08d}"
    order_status, financial_status, fulfillment_status = (
        SCENARIO_STATES[scenario]
    )

    coupon_rate = COUPON_RATES[coupon]
    item_records = []

    for line_number, product in enumerate(products, start=1):
        if scenario == "paid_partially_fulfilled" and basket_size == 1:
             quantity = 2
        else:
            quantity = rng.choices([1, 2], weights=[75, 25], k=1)[0]
        unit_price = money(decimal_value(product["price"]))
        unit_cost = money(decimal_value(product["cost"]))

        gross_line_value = money(unit_price * quantity)
        line_discount = money(gross_line_value * coupon_rate)
        line_revenue = money(gross_line_value - line_discount)
        gross_margin = money(line_revenue - unit_cost * quantity)

        item_records.append({
            "order_item_id": f"ITEM-V2-{(order_number - 1) * 4 + line_number:08d}",
            "order_id": order_id,
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "category": product["category"],
            "quantity": quantity,
            "fulfilled_quantity": 0,
            "unit_price": unit_price,
            "unit_cost": unit_cost,
            "gross_line_value": gross_line_value,
            "discount": line_discount,
            "line_revenue": line_revenue,
            "gross_margin": gross_margin,
            "item_refund_amount": ZERO,
        })

    allocate_fulfilled_quantities(item_records, fulfillment_status, rng)

    subtotal = money(sum(
        (item["gross_line_value"] for item in item_records), ZERO
    ))
    discount = money(sum(
        (item["discount"] for item in item_records), ZERO
    ))
    item_revenue = money(subtotal - discount)

    shipping_method = dimension["shipping_method"]
    if shipping_method == "free_shipping":
        shipping = ZERO
    else:
        shipping = rng.choice(
            inputs["shipping_by_method"].get(
                shipping_method,
                inputs["shipping_by_method"]["standard"],
            )
        )

    tax_rate = rng.choice(inputs["tax_rates"])
    tax = money(item_revenue * tax_rate)
    gross_order_value = money(item_revenue + shipping + tax)

    amount_captured = ZERO
    item_refund_amount = ZERO
    shipping_refund_amount = ZERO
    tax_refund_amount = ZERO

    payment_captured_at = None
    cancelled_at = None
    fulfilled_at = None
    delivered_at = None
    refund_processed_at = None

    if financial_status in ("paid", "partially_refunded", "refunded"):
        amount_captured = gross_order_value
        payment_captured_at = order_timestamp + timedelta(
            hours=rng.randint(0, 48)
        )

    if scenario == "cancelled_before_capture":
        cancelled_at = order_timestamp + timedelta(
            hours=rng.randint(1, 48)
        )

    elif scenario == "cancelled_after_capture":
        cancelled_at = payment_captured_at + timedelta(
            hours=rng.randint(1, 48)
        )
        for item in item_records:
            item["item_refund_amount"] = item["line_revenue"]
        item_refund_amount = item_revenue
        shipping_refund_amount = shipping
        tax_refund_amount = tax
        refund_processed_at = cancelled_at + timedelta(
            hours=rng.randint(1, 72)
        )

    elif scenario == "partially_refunded":
        fulfilled_at = payment_captured_at + timedelta(
            days=rng.randint(1, 4)
        )
        delivered_at = fulfilled_at + timedelta(
            days=rng.randint(1, 5)
        )
        chosen_item = rng.choice(item_records)
        refund_rate = Decimal(str(rng.uniform(0.10, 0.75)))
        chosen_item["item_refund_amount"] = min(
            chosen_item["line_revenue"],
            money(chosen_item["line_revenue"] * refund_rate),
        )
        item_refund_amount = chosen_item["item_refund_amount"]
        refund_processed_at = delivered_at + timedelta(
            days=rng.randint(1, 14)
        )

    elif scenario == "refunded_after_fulfillment":
        fulfilled_at = payment_captured_at + timedelta(
            days=rng.randint(1, 4)
        )
        delivered_at = fulfilled_at + timedelta(
            days=rng.randint(1, 5)
        )
        for item in item_records:
            item["item_refund_amount"] = item["line_revenue"]
        item_refund_amount = item_revenue
        shipping_refund_amount = shipping
        tax_refund_amount = tax
        refund_processed_at = delivered_at + timedelta(
            days=rng.randint(1, 14)
        )

    elif fulfillment_status == "partial":
        fulfilled_at = payment_captured_at + timedelta(
            days=rng.randint(1, 4)
        )

    elif fulfillment_status == "fulfilled":
        fulfilled_at = payment_captured_at + timedelta(
            days=rng.randint(1, 4)
        )
        delivered_at = fulfilled_at + timedelta(
            days=rng.randint(1, 5)
        )

    refund_amount = money(
        item_refund_amount + shipping_refund_amount + tax_refund_amount
    )
    net_revenue = money(amount_captured - refund_amount)

    if order_status == "cancelled" or financial_status == "voided":
        amount_outstanding = ZERO
    else:
        amount_outstanding = money(gross_order_value - amount_captured)

    order = {
        "order_id": order_id,
        "customer_id": customer["customer_id"],
        "order_timestamp": format_timestamp(order_timestamp),
        "order_status": order_status,
        "financial_status": financial_status,
        "fulfillment_status": fulfillment_status,
        "payment_captured_at": format_timestamp(payment_captured_at),
        "cancelled_at": format_timestamp(cancelled_at),
        "fulfilled_at": format_timestamp(fulfilled_at),
        "delivered_at": format_timestamp(delivered_at),
        "refund_processed_at": format_timestamp(refund_processed_at),
        "item_count": basket_size,
        "total_quantity": sum(item["quantity"] for item in item_records),
        "subtotal": format_money(subtotal),
        "discount": format_money(discount),
        "shipping": format_money(shipping),
        "tax": format_money(tax),
        "gross_order_value": format_money(gross_order_value),
        "amount_captured": format_money(amount_captured),
        "item_refund_amount": format_money(item_refund_amount),
        "shipping_refund_amount": format_money(shipping_refund_amount),
        "tax_refund_amount": format_money(tax_refund_amount),
        "refund_amount": format_money(refund_amount),
        "net_revenue": format_money(net_revenue),
        "amount_outstanding": format_money(amount_outstanding),
        "currency": "USD",
        **dimension,
        "coupon_code": coupon,
    }

    for item in item_records:
        for column in (
            "unit_price",
            "unit_cost",
            "gross_line_value",
            "discount",
            "line_revenue",
            "gross_margin",
            "item_refund_amount",
        ):
            item[column] = format_money(item[column])

    return order, item_records


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def generate(
    orders: int = DEFAULT_ORDERS,
    seed: int = DEFAULT_SEED,
    days: int = DEFAULT_DAYS,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    overwrite: bool = False,
) -> dict:
    if orders != DEFAULT_ORDERS:
        raise ValueError("This version requires exactly 30,000 orders.")
    if days <= 0:
        raise ValueError("--days must be greater than zero.")

    output_dir.mkdir(parents=True, exist_ok=True)

    orders_path = output_dir / "shopify_orders_v2.csv"
    items_path = output_dir / "shopify_order_items_v2.csv"
    metadata_path = output_dir / "generation_metadata.json"

    existing_outputs = [
        path for path in (orders_path, items_path, metadata_path)
        if path.exists() and path.stat().st_size > 0
    ]
    if existing_outputs and not overwrite:
        names = ", ".join(path.name for path in existing_outputs)
        raise FileExistsError(
            f"Output files already contain data: {names}. "
            "Use --overwrite only if you intend to replace them."
        )

    rng = random.Random(seed)
    inputs = load_inputs()

    basket_sizes = build_basket_sizes(orders, rng)
    scenarios = build_scenarios(orders, rng)
    coupons = build_coupons(basket_sizes, rng)

    end_date = START_DATE + timedelta(days=days)
    total_seconds = int((end_date - START_DATE).total_seconds())

    order_rows = []
    item_rows = []

    for index in range(orders):
        customer = rng.choice(inputs["customers"])
        dimension = rng.choice(inputs["dimension_rows"])
        basket_size = basket_sizes[index]
        scenario = scenarios[index]
        coupon = coupons[index]

        products = choose_products(inputs, basket_size, rng)

        # Partial fulfillment needs at least two units. Ensure this
        # condition without changing the exact basket-size distribution.

        offset = rng.randint(0, max(0, total_seconds - 1))
        order_timestamp = START_DATE + timedelta(seconds=offset)

        order, items = generate_order(
            order_number=index + 1,
            customer=customer,
            dimension=dimension,
            products=products,
            basket_size=basket_size,
            coupon=coupon,
            scenario=scenario,
            inputs=inputs,
            rng=rng,
            order_timestamp=order_timestamp,
        )

        order_rows.append(order)
        item_rows.extend(items)

    write_csv(orders_path, ORDER_COLUMNS, order_rows)
    write_csv(items_path, ITEM_COLUMNS, item_rows)

    metadata = {
        "dataset": "Puffy synthetic Shopify v2",
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "seed": seed,
        "parameters": {
            "orders": orders,
            "days": days,
            "start_date": START_DATE.strftime("%Y-%m-%d"),
            "end_date_exclusive": end_date.strftime("%Y-%m-%d"),
            "currency": "USD",
        },
        "source_files": [
            "data/synthetic/customers.csv",
            "data/synthetic/products.csv",
            "data/synthetic/shopify_orders.csv",
            "data/synthetic/shopify_order_items.csv",
        ],
        "source_counts": {
            "customers": inputs["source_customer_count"],
            "active_products": inputs["active_product_count"],
        },
        "row_counts": {
            "orders": len(order_rows),
            "order_items": len(item_rows),
        },
        "basket_size_counts": dict(Counter(basket_sizes)),
        "lifecycle_scenario_counts": dict(Counter(scenarios)),
        "coupon_counts": dict(Counter(coupons)),
        "assumptions": [
            "All generated records are fictional synthetic data.",
            "Only active products are selected.",
            "Product category weights are based on v1 item category counts.",
            "Product prices and costs use the source product catalogue.",
            "Coupon labels determine the discount rate; NONE means zero discount.",
            "BUNDLE20 is assigned only to baskets with at least two lines.",
            "Free shipping always has a zero shipping charge.",
            "Standard and express shipping charges are sampled from positive v1 amounts.",
            "Tax is calculated on discounted merchandise value using pooled v1 tax rates.",
            "Net revenue equals amount captured less refunds.",
            "Refunds may occur after fulfillment and delivery.",
            "A refund does not imply a physical product return.",
            "Marketing dimensions are sampled as complete combinations from v1 orders.",
        ],
        "checksums_sha256": {
            orders_path.name: sha256_file(orders_path),
            items_path.name: sha256_file(items_path),
        },
    }

    with metadata_path.open("w", encoding="utf-8") as handle:
        json.dump(metadata, handle, indent=2)

    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate the separate synthetic Shopify v2 dataset."
    )
    parser.add_argument("--orders", type=int, default=DEFAULT_ORDERS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--days", type=int, default=DEFAULT_DAYS)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing non-empty v2 output files.",
    )
    args = parser.parse_args()

    metadata = generate(
        orders=args.orders,
        seed=args.seed,
        days=args.days,
        output_dir=args.output_dir,
        overwrite=args.overwrite,
    )

    print("Shopify v2 generation completed.")
    print(f"Orders: {metadata['row_counts']['orders']:,}")
    print(f"Order items: {metadata['row_counts']['order_items']:,}")
    print(f"Output directory: {args.output_dir}")
    print(f"Basket sizes: {metadata['basket_size_counts']}")
    print(f"Lifecycle scenarios: {metadata['lifecycle_scenario_counts']}")
    print(f"Coupons: {metadata['coupon_counts']}")


if __name__ == "__main__":
    main()
