
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "data" / "synthetic" / "finance"

DEFAULT_SEED = 20261223
START_DATE = date(2026, 1, 1)
END_DATE = date(2026, 12, 31)

CENT = Decimal("0.01")
ZERO = Decimal("0.00")


def money(value) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def random_date(rng, start: date, end: date) -> date:
    days = (end - start).days
    return start + timedelta(days=rng.randint(0, days))


def date_text(value: date) -> str:
    return value.isoformat()


CHART_OF_ACCOUNTS = [
    ("1000", "Operating Cash", "asset", "debit", "Current Assets"),
    ("1010", "Merchant Clearing", "asset", "debit", "Current Assets"),
    ("1200", "Inventory", "asset", "debit", "Current Assets"),
    ("2000", "Accounts Payable", "liability", "credit", "Current Liabilities"),
    ("2100", "Sales Tax Payable", "liability", "credit", "Current Liabilities"),
    ("3000", "Retained Earnings", "equity", "credit", "Equity"),
    ("4000", "Product Revenue", "revenue", "credit", "Operating Revenue"),
    ("4010", "Shipping Revenue", "revenue", "credit", "Operating Revenue"),
    ("4020", "Sales Discounts", "contra_revenue", "debit", "Contra Revenue"),
    ("4030", "Sales Returns and Refunds", "contra_revenue", "debit", "Contra Revenue"),
    ("5000", "Cost of Goods Sold", "expense", "debit", "Cost of Sales"),
    ("6100", "Marketing and Advertising", "expense", "debit", "Operating Expenses"),
    ("6200", "Software and SaaS", "expense", "debit", "Operating Expenses"),
    ("6300", "Cloud Infrastructure", "expense", "debit", "Operating Expenses"),
    ("6400", "Payroll and Contractors", "expense", "debit", "Operating Expenses"),
    ("6500", "Logistics and Fulfilment", "expense", "debit", "Operating Expenses"),
    ("6600", "Professional Services", "expense", "debit", "Operating Expenses"),
    ("6700", "Payment Processing Fees", "expense", "debit", "Operating Expenses"),
]

ACCOUNT_NAMES = {row[0]: row[1] for row in CHART_OF_ACCOUNTS}

EXPENSE_ACCOUNTS = [
    ("6100", "Marketing"),
    ("6200", "Technology"),
    ("6300", "Technology"),
    ("6400", "People"),
    ("6500", "Operations"),
    ("6600", "Corporate"),
]

VENDOR_TYPES = [
    "Marketing Agency",
    "Software Provider",
    "Cloud Provider",
    "Staffing Provider",
    "Logistics Provider",
    "Professional Services",
    "Packaging Supplier",
]

VENDOR_PREFIXES = [
    "Northstar", "BluePeak", "Summit", "Cedar", "Brightline",
    "Evergreen", "Vertex", "Pioneer", "SilverOak", "Atlas",
    "Clearwater", "Redwood", "Horizon", "Meridian", "Oakstone",
]

VENDOR_SUFFIXES = [
    "Solutions", "Services", "Partners", "Systems", "Group",
    "Technologies", "Global", "Consulting", "Supply", "Digital",
]

JOURNAL_COLUMNS = [
    "journal_entry_id",
    "journal_date",
    "period",
    "source_system",
    "source_document_id",
    "description",
    "status",
    "currency",
]

JOURNAL_LINE_COLUMNS = [
    "journal_line_id",
    "journal_entry_id",
    "account_code",
    "account_name",
    "description",
    "debit",
    "credit",
    "currency",
]

INVOICE_COLUMNS = [
    "invoice_id",
    "vendor_id",
    "vendor_name",
    "invoice_number",
    "invoice_date",
    "due_date",
    "currency",
    "invoice_amount",
    "amount_paid",
    "outstanding_amount",
    "invoice_status",
    "journal_entry_id",
]

INVOICE_LINE_COLUMNS = [
    "invoice_line_id",
    "invoice_id",
    "line_number",
    "account_code",
    "account_name",
    "department",
    "description",
    "quantity",
    "unit_price",
    "line_amount",
]

PAYMENT_COLUMNS = [
    "payment_id",
    "invoice_id",
    "vendor_id",
    "payment_date",
    "payment_method",
    "payment_reference",
    "currency",
    "payment_amount",
    "journal_entry_id",
]

BUDGET_COLUMNS = [
    "budget_id",
    "budget_year",
    "budget_month",
    "period",
    "department",
    "account_code",
    "account_name",
    "currency",
    "budget_amount",
    "budget_version",
]


def write_csv(path: Path, columns: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def generate_chart_of_accounts() -> list[dict]:
    rows = []
    for code, name, category, normal_balance, account_group in CHART_OF_ACCOUNTS:
        rows.append({
            "account_code": code,
            "account_name": name,
            "account_type": category,
            "normal_balance": normal_balance,
            "account_group": account_group,
            "is_active": "true",
            "currency": "USD",
        })
    return rows


def generate_vendors(rng, count: int = 35) -> list[dict]:
    rows = []
    used_names = set()

    for index in range(1, count + 1):
        while True:
            name = (
                f"{rng.choice(VENDOR_PREFIXES)} "
                f"{rng.choice(VENDOR_SUFFIXES)}"
            )
            if name not in used_names:
                used_names.add(name)
                break

        vendor_type = VENDOR_TYPES[(index - 1) % len(VENDOR_TYPES)]
        terms = rng.choice([15, 30, 30, 45, 60])

        rows.append({
            "vendor_id": f"VEN-{index:04d}",
            "vendor_name": name,
            "vendor_type": vendor_type,
            "payment_terms_days": terms,
            "currency": "USD",
            "country": rng.choice(["US", "GB", "CA", "AU"]),
            "is_active": "true",
        })

    return rows


def add_journal(
    journal_entries: list[dict],
    journal_lines: list[dict],
    entry_id: str,
    entry_date: date,
    source_system: str,
    source_document_id: str,
    description: str,
    lines: list[dict],
) -> None:
    debit_total = sum((money(line["debit"]) for line in lines), ZERO)
    credit_total = sum((money(line["credit"]) for line in lines), ZERO)

    if debit_total != credit_total:
        raise ValueError(
            f"Unbalanced journal {entry_id}: "
            f"debits={debit_total}, credits={credit_total}"
        )

    if debit_total <= ZERO:
        raise ValueError(f"Journal {entry_id} has no posting value.")

    journal_entries.append({
        "journal_entry_id": entry_id,
        "journal_date": date_text(entry_date),
        "period": entry_date.strftime("%Y-%m"),
        "source_system": source_system,
        "source_document_id": source_document_id,
        "description": description,
        "status": "posted",
        "currency": "USD",
    })

    for index, line in enumerate(lines, start=1):
        account_code = line["account_code"]
        debit = money(line["debit"])
        credit = money(line["credit"])

        if debit < ZERO or credit < ZERO or (debit > ZERO and credit > ZERO):
            raise ValueError(f"Invalid debit/credit line in {entry_id}.")

        journal_lines.append({
            "journal_line_id": f"{entry_id}-L{index:02d}",
            "journal_entry_id": entry_id,
            "account_code": account_code,
            "account_name": ACCOUNT_NAMES[account_code],
            "description": line["description"],
            "debit": f"{debit:.2f}",
            "credit": f"{credit:.2f}",
            "currency": "USD",
        })


def generate_commerce_journals(rng, entries, lines) -> None:
    """Create clearly labelled synthetic monthly commerce summaries."""
    for month in range(1, 13):
        product_revenue = money(rng.randint(420000, 650000))
        shipping_revenue = money(rng.randint(18000, 42000))
        sales_tax = money(rng.randint(22000, 48000))
        discounts = money(rng.randint(12000, 28000))
        returns = money(rng.randint(8000, 24000))

        clearing = money(
            product_revenue + shipping_revenue + sales_tax
            - discounts - returns
        )

        month_end = (
            date(2026, month + 1, 1) - timedelta(days=1)
            if month < 12 else END_DATE
        )
        period = f"2026-{month:02d}"

        # 1. Record commerce revenue and merchant clearing receivable.
        add_journal(
            entries, lines,
            f"JE-SALES-{period.replace('-', '')}",
            month_end,
            "synthetic_commerce_scenario",
            f"COMMERCE-{period}",
            f"Synthetic monthly commerce revenue summary for {period}",
            [
                {"account_code": "1010", "debit": clearing, "credit": ZERO,
                 "description": "Merchant settlement receivable"},
                {"account_code": "4020", "debit": discounts, "credit": ZERO,
                 "description": "Sales discounts"},
                {"account_code": "4030", "debit": returns, "credit": ZERO,
                 "description": "Sales returns and refunds"},
                {"account_code": "4000", "debit": ZERO, "credit": product_revenue,
                 "description": "Product revenue"},
                {"account_code": "4010", "debit": ZERO, "credit": shipping_revenue,
                 "description": "Shipping revenue"},
                {"account_code": "2100", "debit": ZERO, "credit": sales_tax,
                 "description": "Sales tax collected"},
            ],
        )

        # 2. Record cost of goods sold.
        cogs = money(product_revenue * Decimal(str(rng.uniform(0.36, 0.46))))
        add_journal(
            entries, lines,
            f"JE-COGS-{period.replace('-', '')}",
            month_end,
            "synthetic_commerce_scenario",
            f"COGS-{period}",
            f"Synthetic monthly cost of goods sold for {period}",
            [
                {"account_code": "5000", "debit": cogs, "credit": ZERO,
                 "description": "Cost of goods sold"},
                {"account_code": "1200", "debit": ZERO, "credit": cogs,
                 "description": "Inventory relieved"},
            ],
        )

        # 3. Record merchant processing fees.
        processing_fees = money(clearing * Decimal("0.029"))
        add_journal(
            entries, lines,
            f"JE-FEES-{period.replace('-', '')}",
            month_end,
            "synthetic_commerce_scenario",
            f"FEES-{period}",
            f"Synthetic payment processing fees for {period}",
            [
                {"account_code": "6700", "debit": processing_fees, "credit": ZERO,
                 "description": "Payment processing fees"},
                {"account_code": "1010", "debit": ZERO, "credit": processing_fees,
                 "description": "Merchant clearing fees"},
            ],
        )

        # 4. Transfer net merchant settlements into operating cash.
        settlement = money(clearing - processing_fees)
        add_journal(
            entries, lines,
            f"JE-SETTLEMENT-{period.replace('-', '')}",
            month_end,
            "synthetic_merchant_settlement",
            f"SETTLEMENT-{period}",
            f"Synthetic merchant settlement to operating cash for {period}",
            [
                {"account_code": "1000", "debit": settlement, "credit": ZERO,
                 "description": "Merchant settlement received into operating cash"},
                {"account_code": "1010", "debit": ZERO, "credit": settlement,
                 "description": "Merchant clearing settled to operating cash"},
            ],
        )


def generate_ap_data(rng, vendors, entries, journal_lines):
    invoices = []
    invoice_lines = []
    payments = []
    vendor_lookup = {v["vendor_id"]: v for v in vendors}
    invoice_payment_totals = defaultdict(lambda: ZERO)
    invoice_counter = 0
    payment_counter = 0

    for month in range(1, 13):
        month_start = date(2026, month, 1)
        month_end = (
            date(2026, month + 1, 1) - timedelta(days=1)
            if month < 12 else END_DATE
        )

        for _ in range(40):
            invoice_counter += 1
            invoice_id = f"INV-{invoice_counter:05d}"
            vendor = rng.choice(vendors)
            invoice_date = random_date(rng, month_start, month_end)
            terms = int(vendor["payment_terms_days"])
            due_date = invoice_date + timedelta(days=terms)
            line_count = rng.randint(1, 3)
            raw_lines = []
            remaining = money(rng.randint(1200, 18000))

            for line_no in range(1, line_count + 1):
                if line_no == line_count:
                    amount = remaining
                else:
                    amount = money(
                        remaining * Decimal(str(rng.uniform(0.20, 0.65)))
                    )
                    remaining = money(remaining - amount)

                account_code, department = rng.choice(EXPENSE_ACCOUNTS)
                quantity = 1
                unit_price = amount

                # Preserve the exact allocated line total.
                raw_lines.append({
                    "invoice_line_id": f"{invoice_id}-L{line_no:02d}",
                    "invoice_id": invoice_id,
                    "line_number": line_no,
                    "account_code": account_code,
                    "account_name": ACCOUNT_NAMES[account_code],
                    "department": department,
                    "description": f"{ACCOUNT_NAMES[account_code]} service",
                    "quantity": quantity,
                    "unit_price": f"{unit_price:.2f}",
                    "line_amount": f"{amount:.2f}",
                })

            invoice_total = sum(
                (money(row["line_amount"]) for row in raw_lines), ZERO
            )

            journal_id = f"JE-AP-{invoice_counter:05d}"
            posting_lines = [
                {
                    "account_code": row["account_code"],
                    "debit": money(row["line_amount"]),
                    "credit": ZERO,
                    "description": row["description"],
                }
                for row in raw_lines
            ]
            posting_lines.append({
                "account_code": "2000",
                "debit": ZERO,
                "credit": invoice_total,
                "description": "Accounts payable recognised",
            })

            add_journal(
                entries, journal_lines,
                journal_id, invoice_date,
                "synthetic_accounts_payable", invoice_id,
                f"Vendor invoice {invoice_id}", posting_lines,
            )

            invoice_lines.extend(raw_lines)

            # Payment behaviour: some paid, some partially paid, some unpaid.
            payment_pattern = rng.random()
            if payment_pattern < 0.68:
                payment_target = invoice_total
            elif payment_pattern < 0.82:
                payment_target = money(
                    invoice_total * Decimal(str(rng.uniform(0.25, 0.75)))
                )
            else:
                payment_target = ZERO

            paid_so_far = ZERO
            while paid_so_far < payment_target:
                outstanding = money(payment_target - paid_so_far)
                payment_amount = outstanding
                payment_date = random_date(
                    rng,
                    invoice_date,
                    min(END_DATE, invoice_date + timedelta(days=terms + 15)),
                )

                payment_counter += 1
                payment_id = f"PAY-{payment_counter:05d}"
                payment_journal_id = f"JE-PAY-{payment_counter:05d}"

                add_journal(
                    entries, journal_lines,
                    payment_journal_id, payment_date,
                    "synthetic_accounts_payable", payment_id,
                    f"Payment against vendor invoice {invoice_id}",
                    [
                        {"account_code": "2000", "debit": payment_amount,
                         "credit": ZERO, "description": "Accounts payable settled"},
                        {"account_code": "1000", "debit": ZERO,
                         "credit": payment_amount, "description": "Cash payment"},
                    ],
                )

                payments.append({
                    "payment_id": payment_id,
                    "invoice_id": invoice_id,
                    "vendor_id": vendor["vendor_id"],
                    "payment_date": date_text(payment_date),
                    "payment_method": rng.choice(
                        ["bank_transfer", "ACH", "wire"]
                    ),
                    "payment_reference": f"BNK-{payment_counter:07d}",
                    "currency": "USD",
                    "payment_amount": f"{payment_amount:.2f}",
                    "journal_entry_id": payment_journal_id,
                })

                paid_so_far = money(paid_so_far + payment_amount)
                invoice_payment_totals[invoice_id] = money(
                    invoice_payment_totals[invoice_id] + payment_amount
                )

            outstanding = money(invoice_total - paid_so_far)
            if outstanding == ZERO:
                status = "paid"
            elif paid_so_far > ZERO:
                status = "partially_paid"
            elif due_date < END_DATE:
                status = "overdue"
            else:
                status = "unpaid"

            invoices.append({
                "invoice_id": invoice_id,
                "vendor_id": vendor["vendor_id"],
                "vendor_name": vendor["vendor_name"],
                "invoice_number": f"{vendor['vendor_id']}-{2026}-{invoice_counter:05d}",
                "invoice_date": date_text(invoice_date),
                "due_date": date_text(due_date),
                "currency": "USD",
                "invoice_amount": f"{invoice_total:.2f}",
                "amount_paid": f"{paid_so_far:.2f}",
                "outstanding_amount": f"{outstanding:.2f}",
                "invoice_status": status,
                "journal_entry_id": journal_id,
            })

    return invoices, invoice_lines, payments


def generate_budgets(rng) -> list[dict]:
    rows = []
    departments = [
        ("Marketing", "6100", 45000),
        ("Technology", "6200", 22000),
        ("Technology", "6300", 18000),
        ("People", "6400", 85000),
        ("Operations", "6500", 38000),
        ("Corporate", "6600", 16000),
    ]

    counter = 0
    for month in range(1, 13):
        for department, account_code, base_amount in departments:
            counter += 1
            variance = Decimal(str(rng.uniform(0.90, 1.12)))
            amount = money(Decimal(base_amount) * variance)

            rows.append({
                "budget_id": f"BUD-{counter:04d}",
                "budget_year": 2026,
                "budget_month": month,
                "period": f"2026-{month:02d}",
                "department": department,
                "account_code": account_code,
                "account_name": ACCOUNT_NAMES[account_code],
                "currency": "USD",
                "budget_amount": f"{amount:.2f}",
                "budget_version": "approved_v1",
            })

    return rows


def validate_dataset(
    journal_entries,
    journal_lines,
    invoices,
    invoice_lines,
    payments,
) -> dict:
    entry_ids = {row["journal_entry_id"] for row in journal_entries}
    totals = defaultdict(lambda: {"debit": ZERO, "credit": ZERO})

    for line in journal_lines:
        entry_id = line["journal_entry_id"]
        totals[entry_id]["debit"] += money(line["debit"])
        totals[entry_id]["credit"] += money(line["credit"])

    if set(totals) != entry_ids:
        raise ValueError("Journal headers and journal lines do not match.")

    unbalanced = [
        entry_id for entry_id, values in totals.items()
        if money(values["debit"]) != money(values["credit"])
    ]
    if unbalanced:
        raise ValueError(f"Unbalanced journal entries: {unbalanced[:5]}")

    line_totals = defaultdict(lambda: ZERO)
    for row in invoice_lines:
        line_totals[row["invoice_id"]] += money(row["line_amount"])

    payment_totals = defaultdict(lambda: ZERO)
    for row in payments:
        payment_totals[row["invoice_id"]] += money(row["payment_amount"])

    invoice_ids = {row["invoice_id"] for row in invoices}
    if set(line_totals) != invoice_ids:
        raise ValueError("Invoice lines do not reconcile to invoice headers.")

    for invoice in invoices:
        invoice_id = invoice["invoice_id"]
        invoice_amount = money(invoice["invoice_amount"])
        paid = money(invoice["amount_paid"])
        outstanding = money(invoice["outstanding_amount"])

        if money(line_totals[invoice_id]) != invoice_amount:
            raise ValueError(f"Invoice line mismatch: {invoice_id}")

        if money(payment_totals[invoice_id]) != paid:
            raise ValueError(f"Invoice payment mismatch: {invoice_id}")

        if money(paid + outstanding) != invoice_amount:
            raise ValueError(f"Invoice balance mismatch: {invoice_id}")

        if paid > invoice_amount:
            raise ValueError(f"Overpayment detected: {invoice_id}")

    return {
        "journal_entries_balanced": len(journal_entries),
        "journal_lines_checked": len(journal_lines),
        "invoice_headers_reconciled": len(invoices),
        "invoice_lines_reconciled": len(invoice_lines),
        "invoice_payments_reconciled": len(payments),
        "unbalanced_journal_entries": 0,
        "invoice_reconciliation_failures": 0,
        "validation_status": "PASS",
    }


def generate(output_dir: Path, seed: int, overwrite: bool) -> dict:
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    filenames = [
        "chart_of_accounts.csv",
        "vendors.csv",
        "gl_journal_entries.csv",
        "gl_journal_lines.csv",
        "ap_invoices.csv",
        "ap_invoice_lines.csv",
        "invoice_payments.csv",
        "budgets.csv",
        "generation_metadata.json",
    ]

    existing = [
        output_dir / name for name in filenames
        if (output_dir / name).exists()
        and (output_dir / name).stat().st_size > 0
    ]
    if existing and not overwrite:
        raise FileExistsError(
            "Existing Finance outputs detected. Use --overwrite "
            "only if you intend to replace them."
        )

    accounts = generate_chart_of_accounts()
    vendors = generate_vendors(rng)

    journal_entries = []
    journal_lines = []

    generate_commerce_journals(rng, journal_entries, journal_lines)

    invoices, invoice_lines, payments = generate_ap_data(
        rng, vendors, journal_entries, journal_lines
    )

    budgets = generate_budgets(rng)

    datasets = {
        "chart_of_accounts.csv": (
            ["account_code", "account_name", "account_type",
             "normal_balance", "account_group", "is_active", "currency"],
            accounts,
        ),
        "vendors.csv": (
            ["vendor_id", "vendor_name", "vendor_type",
             "payment_terms_days", "currency", "country", "is_active"],
            vendors,
        ),
        "gl_journal_entries.csv": (JOURNAL_COLUMNS, journal_entries),
        "gl_journal_lines.csv": (JOURNAL_LINE_COLUMNS, journal_lines),
        "ap_invoices.csv": (INVOICE_COLUMNS, invoices),
        "ap_invoice_lines.csv": (INVOICE_LINE_COLUMNS, invoice_lines),
        "invoice_payments.csv": (PAYMENT_COLUMNS, payments),
        "budgets.csv": (BUDGET_COLUMNS, budgets),
    }

    for filename, (columns, rows) in datasets.items():
        write_csv(output_dir / filename, columns, rows)

    validation = validate_dataset(
        journal_entries, journal_lines, invoices, invoice_lines, payments
    )

    metadata = {
        "dataset": "Puffy Enterprise Finance Synthetic Dataset",
        "version": "1.0.0",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "seed": seed,
        "currency": "USD",
        "period_start": date_text(START_DATE),
        "period_end": date_text(END_DATE),
        "accounting_basis": "accrual",
        "journal_policy": "double_entry",
        "commerce_source_note": (
            "Monthly commerce journals are synthetic scenarios. "
            "They are not reconciled to Shopify V2 source transactions."
        ),
        "row_counts": {
            filename.removesuffix(".csv"): len(rows)
            for filename, (_, rows) in datasets.items()
        },
        "validation": validation,
        "checksums_sha256": {
            filename: sha256_file(output_dir / filename)
            for filename in datasets
        },
    }

    with (output_dir / "generation_metadata.json").open(
        "w", encoding="utf-8"
    ) as handle:
        json.dump(metadata, handle, indent=2)

    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate Puffy synthetic Finance and Accounting data."
    )
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    metadata = generate(args.output_dir, args.seed, args.overwrite)

    print("Finance dataset generation completed.")
    print(f"Output directory: {args.output_dir}")
    print(f"Seed: {metadata['seed']}")
    print(f"Validation: {metadata['validation']['validation_status']}")
    print("Row counts:")
    for name, count in metadata["row_counts"].items():
        print(f"  {name}: {count:,}")


if __name__ == "__main__":
    main()
