import csv
import hashlib
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "synthetic" / "finance"

FILES = [
    "chart_of_accounts.csv",
    "vendors.csv",
    "gl_journal_entries.csv",
    "gl_journal_lines.csv",
    "ap_invoices.csv",
    "ap_invoice_lines.csv",
    "invoice_payments.csv",
    "budgets.csv",
]


def load_csv(filename):
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def find_column(rows, candidates, filename):
    if not rows:
        raise ValueError(f"{filename} contains no data rows.")

    for candidate in candidates:
        if candidate in rows[0]:
            return candidate

    raise ValueError(
        f"Could not find any of {candidates} in {filename}. "
        f"Available columns: {list(rows[0].keys())}"
    )


def decimal_value(value):
    return Decimal(str(value or "0").replace(",", "").strip())


def check_unique(rows, column, filename):
    values = [row[column] for row in rows]
    if len(values) != len(set(values)):
        raise AssertionError(f"Duplicate values in {filename}: {column}")


def check_foreign_key(child_rows, child_column, valid_values, description):
    invalid = [
        row[child_column]
        for row in child_rows
        if row[child_column] not in valid_values
    ]
    if invalid:
        raise AssertionError(
            f"{description}: {len(invalid)} invalid references. "
            f"Examples: {invalid[:5]}"
        )


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    print("Starting independent finance dataset validation...\n")

    data = {name: load_csv(name) for name in FILES}

    for name, rows in data.items():
        print(f"LOADED  {name}: {len(rows):,} rows")

    accounts = data["chart_of_accounts.csv"]
    vendors = data["vendors.csv"]
    entries = data["gl_journal_entries.csv"]
    journal_lines = data["gl_journal_lines.csv"]
    invoices = data["ap_invoices.csv"]
    invoice_lines = data["ap_invoice_lines.csv"]
    payments = data["invoice_payments.csv"]

    # 1. Primary key checks
    account_id = find_column(
        accounts, ["account_code", "account_id"], "chart_of_accounts.csv"
    )
    vendor_id = find_column(
        vendors, ["vendor_id", "vendor_code"], "vendors.csv"
    )
    entry_id = find_column(
        entries, ["journal_entry_id", "entry_id"], "gl_journal_entries.csv"
    )
    line_entry_id = find_column(
        journal_lines, ["journal_entry_id", "entry_id"], "gl_journal_lines.csv"
    )
    invoice_id = find_column(
        invoices, ["invoice_id", "ap_invoice_id"], "ap_invoices.csv"
    )
    invoice_line_id = find_column(
        invoice_lines, ["invoice_line_id", "line_id"], "ap_invoice_lines.csv"
    )
    payment_id = find_column(
        payments, ["payment_id", "invoice_payment_id"], "invoice_payments.csv"
    )

    check_unique(accounts, account_id, "chart_of_accounts.csv")
    check_unique(vendors, vendor_id, "vendors.csv")
    check_unique(entries, entry_id, "gl_journal_entries.csv")
    check_unique(invoices, invoice_id, "ap_invoices.csv")
    check_unique(invoice_lines, invoice_line_id, "ap_invoice_lines.csv")
    check_unique(payments, payment_id, "invoice_payments.csv")

    print("\nPASS  Primary key uniqueness")

    # 2. Journal header and line relationships
    check_foreign_key(
        journal_lines,
        line_entry_id,
        {row[entry_id] for row in entries},
        "Journal line to journal header",
    )

    line_account_id = find_column(
        journal_lines,
        ["account_code", "account_id"],
        "gl_journal_lines.csv",
    )
    check_foreign_key(
        journal_lines,
        line_account_id,
        {row[account_id] for row in accounts},
        "Journal line to chart of accounts",
    )

    print("PASS  Journal references")

    # 3. Double-entry journal balancing
    debit_col = find_column(
        journal_lines, ["debit", "debit_amount"], "gl_journal_lines.csv"
    )
    credit_col = find_column(
        journal_lines, ["credit", "credit_amount"], "gl_journal_lines.csv"
    )

    balances = defaultdict(lambda: [Decimal("0"), Decimal("0")])

    for row in journal_lines:
        balances[row[line_entry_id]][0] += decimal_value(row[debit_col])
        balances[row[line_entry_id]][1] += decimal_value(row[credit_col])

    unbalanced = {
        key: values
        for key, values in balances.items()
        if values[0] != values[1]
    }

    if unbalanced:
        raise AssertionError(
            f"{len(unbalanced)} unbalanced journal entries. "
            f"Examples: {list(unbalanced.items())[:5]}"
        )

    if set(balances) != {row[entry_id] for row in entries}:
        raise AssertionError("Some journal headers have no journal lines.")

    print(f"PASS  Double-entry balancing: {len(balances):,} entries")

    # 4. Invoice and vendor relationships
    invoice_vendor_col = find_column(
        invoices, ["vendor_id", "vendor_code"], "ap_invoices.csv"
    )

    check_foreign_key(
        invoices,
        invoice_vendor_col,
        {row[vendor_id] for row in vendors},
        "Invoice to vendor",
    )

    invoice_line_invoice_col = find_column(
        invoice_lines, ["invoice_id", "ap_invoice_id"], "ap_invoice_lines.csv"
    )

    check_foreign_key(
        invoice_lines,
        invoice_line_invoice_col,
        {row[invoice_id] for row in invoices},
        "Invoice line to invoice",
    )

    print("PASS  Invoice and vendor relationships")

    # 5. Invoice line reconciliation
    invoice_total_col = find_column(
        invoices,
        ["invoice_amount", "total_amount", "amount"],
        "ap_invoices.csv",
    )
    line_amount_col = find_column(
        invoice_lines,
        ["line_amount", "amount", "total_amount"],
        "ap_invoice_lines.csv",
    )

    line_totals = defaultdict(lambda: Decimal("0"))

    for row in invoice_lines:
        line_totals[row[invoice_line_invoice_col]] += decimal_value(
            row[line_amount_col]
        )

    invoice_mismatches = []

    for row in invoices:
        key = row[invoice_id]
        expected = decimal_value(row[invoice_total_col])
        actual = line_totals[key]

        if expected != actual:
            invoice_mismatches.append((key, expected, actual))

    if invoice_mismatches:
        raise AssertionError(
            f"Invoice line reconciliation failed: "
            f"{invoice_mismatches[:5]}"
        )

    print(f"PASS  Invoice line reconciliation: {len(invoices):,} invoices")

    # 6. Payment reconciliation
    payment_invoice_col = find_column(
        payments, ["invoice_id", "ap_invoice_id"], "invoice_payments.csv"
    )
    payment_amount_col = find_column(
        payments,
        ["payment_amount", "amount", "paid_amount"],
        "invoice_payments.csv",
    )

    check_foreign_key(
        payments,
        payment_invoice_col,
        {row[invoice_id] for row in invoices},
        "Payment to invoice",
    )

    paid_totals = defaultdict(lambda: Decimal("0"))

    for row in payments:
        paid_totals[row[payment_invoice_col]] += decimal_value(
            row[payment_amount_col]
        )

    paid_col = find_column(
        invoices, ["paid_amount", "amount_paid"], "ap_invoices.csv"
    )
    outstanding_col = find_column(
        invoices,
        ["outstanding_amount", "amount_outstanding", "balance_due"],
        "ap_invoices.csv",
    )

    payment_mismatches = []

    for row in invoices:
        key = row[invoice_id]
        total = decimal_value(row[invoice_total_col])
        paid = decimal_value(row[paid_col])
        outstanding = decimal_value(row[outstanding_col])
        recorded_payments = paid_totals[key]

        if paid != recorded_payments or paid + outstanding != total:
            payment_mismatches.append(
                (key, total, recorded_payments, paid, outstanding)
            )

    if payment_mismatches:
        raise AssertionError(
            f"Payment reconciliation failed: {payment_mismatches[:5]}"
        )

    print(f"PASS  Payment reconciliation: {len(invoices):,} invoices")

    # 7. Generation metadata and file checksums
    metadata_path = DATA_DIR / "generation_metadata.json"

    if not metadata_path.exists():
        raise FileNotFoundError("generation_metadata.json is missing.")

    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    recorded_hashes = metadata.get(
    "checksums_sha256",
    metadata.get("sha256", metadata.get("checksums", {}))
    )

    if not recorded_hashes:
        raise AssertionError(
            "No SHA256 checksum records found in generation metadata."
        )

    for filename in FILES:
        path = DATA_DIR / filename
        actual_hash = sha256(path)

        expected_hash = recorded_hashes.get(filename)

        if expected_hash is None:
            raise AssertionError(
                f"No checksum recorded for {filename} in metadata."
            )

        if actual_hash != expected_hash:
            raise AssertionError(f"Checksum mismatch: {filename}")

    print("PASS  Source file checksums")

    print("\n" + "=" * 55)
    print("FINANCE DATASET VALIDATION: PASS")
    print("=" * 55)


if __name__ == "__main__":
    main()