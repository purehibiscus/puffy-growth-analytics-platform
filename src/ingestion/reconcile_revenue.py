
import numpy as np
import pandas as pd


def build_revenue_reconciliation(
    orders: pd.DataFrame,
    items: pd.DataFrame,
    tolerance: float = 0.02,
) -> pd.DataFrame:
    """Compare item totals and net revenue with the verified synthetic rules."""
    required_orders = {
        "order_id", "order_status", "subtotal", "discount",
        "shipping", "tax", "refund_amount", "net_revenue",
    }
    required_items = {"order_id", "line_revenue"}

    missing_orders = required_orders - set(orders.columns)
    missing_items = required_items - set(items.columns)

    if missing_orders:
        raise ValueError(
            f"Missing order columns: {', '.join(sorted(missing_orders))}"
        )
    if missing_items:
        raise ValueError(
            f"Missing item columns: {', '.join(sorted(missing_items))}"
        )

    if (
        isinstance(tolerance, bool)
        or not isinstance(tolerance, (int, float))
        or not np.isfinite(tolerance)
        or tolerance <= 0
    ):
        raise ValueError("tolerance must be a finite number greater than zero")

    if orders["order_id"].isna().any() or items["order_id"].isna().any():
        raise ValueError("order_id must not contain missing values")

    if orders["order_id"].astype(str).str.strip().eq("").any():
        raise ValueError("order_id must not contain blank values")

    if items["order_id"].astype(str).str.strip().eq("").any():
        raise ValueError("order_id must not contain blank values")

    if orders["order_id"].duplicated().any():
        raise ValueError("duplicate order_id values found in orders")

    orphaned_ids = set(items["order_id"]) - set(orders["order_id"])
    if orphaned_ids:
        raise ValueError("Item rows contain order_id values with no matching order")

    order_financial_columns = [
        "subtotal", "discount", "shipping", "tax",
        "refund_amount", "net_revenue",
    ]

    validated_orders = orders.copy()

    for column in order_financial_columns:
        numeric_values = pd.to_numeric(
            validated_orders[column], errors="coerce"
        )
        if numeric_values.isna().any() or not np.isfinite(numeric_values).all():
            raise ValueError(
                f"{column} must contain finite numeric values"
            )
        validated_orders[column] = numeric_values

    item_revenue = pd.to_numeric(items["line_revenue"], errors="coerce")
    if item_revenue.isna().any() or not np.isfinite(item_revenue).all():
        raise ValueError("line_revenue must contain finite numeric values")

    validated_items = items.copy()
    validated_items["line_revenue"] = item_revenue

    item_totals = (
        validated_items.groupby("order_id")["line_revenue"]
        .sum()
        .rename("item_revenue")
    )

    result = validated_orders.join(item_totals, on="order_id")
    result["has_items"] = result["item_revenue"].notna()

    result["expected_item_revenue"] = (
        result["subtotal"] - result["discount"]
    )
    result["item_revenue_difference"] = (
        result["item_revenue"] - result["expected_item_revenue"]
    )

    result["expected_net_revenue"] = (
        result["subtotal"]
        - result["discount"]
        + result["shipping"]
        + result["tax"]
        - result["refund_amount"]
    )
    result["net_revenue_difference"] = (
        result["net_revenue"] - result["expected_net_revenue"]
    )

    result["item_revenue_matches"] = (
        result["has_items"]
        & (result["item_revenue_difference"].abs() < tolerance)
    )
    result["net_revenue_matches"] = (
        result["net_revenue_difference"].abs() < tolerance
    )

    return result
