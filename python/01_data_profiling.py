
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATH
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "raw"
    / "vista_source"
    / "Vista-AR-Project-main"
    / "data"
)

csv_files = sorted(DATA_DIR.glob("*.csv"))

print("=" * 70)
print("REVENUELENS - DATA PROFILING")
print("=" * 70)

# --------------------------------------------------
# 2. LOAD AND PROFILE ALL CSV FILES
# --------------------------------------------------

data = {}

for file in csv_files:

    df = pd.read_csv(file)

    data[file.stem] = df

    print("\n" + "=" * 70)
    print(f"DATASET: {file.stem.upper()}")
    print("=" * 70)

    print(f"Rows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    missing = df.isnull().sum()
    missing_percentage = (missing / len(df)) * 100

    missing_report = pd.DataFrame({
        "Missing Count": missing,
        "Missing Percentage": missing_percentage.round(2)
    })

    print(missing_report[missing_report["Missing Count"] > 0])

    print(f"\nDuplicate Rows: {df.duplicated().sum():,}")

    print("\nFirst 3 Records:")
    print(df.head(3).to_string(index=False))


# --------------------------------------------------
# 3. PRIMARY KEY VALIDATION
# --------------------------------------------------

print("\n" + "=" * 70)
print("PRIMARY KEY VALIDATION")
print("=" * 70)

primary_keys = {
    "customers": "customer_id",
    "invoices": "invoice_id",
    "payments": "payment_id",
    "payment_applications": "application_id",
    "disputes": "dispute_id",
    "collection_activity": "activity_id",
    "dim_date": "date_key"
}

for table, key in primary_keys.items():

    df = data[table]

    duplicate_count = df[key].duplicated().sum()
    null_count = df[key].isnull().sum()

    print(f"\n{table.upper()}")
    print(f"Duplicate {key}: {duplicate_count:,}")
    print(f"Null {key}: {null_count:,}")


# --------------------------------------------------
# 4. FOREIGN KEY VALIDATION
# --------------------------------------------------

print("\n" + "=" * 70)
print("FOREIGN KEY VALIDATION")
print("=" * 70)

foreign_keys = [
    ("invoices", "customer_id", "customers", "customer_id"),
    ("payments", "customer_id", "customers", "customer_id"),
    ("payment_applications", "payment_id", "payments", "payment_id"),
    ("payment_applications", "invoice_id", "invoices", "invoice_id"),
    ("disputes", "invoice_id", "invoices", "invoice_id"),
    ("disputes", "customer_id", "customers", "customer_id"),
    ("collection_activity", "invoice_id", "invoices", "invoice_id"),
    ("collection_activity", "customer_id", "customers", "customer_id")
]

for child_table, child_column, parent_table, parent_column in foreign_keys:

    child_values = data[child_table][child_column].dropna()
    parent_values = set(data[parent_table][parent_column].dropna())

    orphan_count = (~child_values.isin(parent_values)).sum()

    print(
        f"{child_table}.{child_column} -> "
        f"{parent_table}.{parent_column}: "
        f"{orphan_count:,} orphan records"
    )


# --------------------------------------------------
# 5. FINANCIAL CONSISTENCY VALIDATION
# --------------------------------------------------

print("\n" + "=" * 70)
print("FINANCIAL CONSISTENCY VALIDATION")
print("=" * 70)

invoices = data["invoices"]
payments = data["payments"]
applications = data["payment_applications"]
disputes = data["disputes"]
activities = data["collection_activity"]


# 5.1 PAYMENT RECONCILIATION

applied_per_payment = (
    applications.groupby("payment_id")["applied_amount"]
    .sum()
    .reset_index(name="total_applied")
)

payment_check = payments.merge(
    applied_per_payment,
    on="payment_id",
    how="left"
)

payment_check["total_applied"] = (
    payment_check["total_applied"].fillna(0)
)

payment_check["expected_applied"] = (
    payment_check["payment_amount"]
    - payment_check["unapplied_amount"]
)

payment_check["difference"] = (
    payment_check["total_applied"]
    - payment_check["expected_applied"]
).round(2)

print("\n1. PAYMENT RECONCILIATION")
print(f"Payments checked: {len(payment_check):,}")

print(
    "Payments with differences above 0.01: "
    f"{(payment_check['difference'].abs() > 0.01).sum():,}"
)


# 5.2 INVOICE APPLICATION CHECK

applied_per_invoice = (
    applications.groupby("invoice_id")["applied_amount"]
    .sum()
    .reset_index(name="total_applied")
)

invoice_check = invoices.merge(
    applied_per_invoice,
    on="invoice_id",
    how="left"
)

invoice_check["total_applied"] = (
    invoice_check["total_applied"].fillna(0)
)

invoice_check["excess_applied"] = (
    invoice_check["total_applied"]
    - invoice_check["invoice_amount"]
).round(2)

over_applied = invoice_check[
    invoice_check["excess_applied"] > 0.01
]

print("\n2. INVOICE APPLICATION CHECK")
print(f"Invoices checked: {len(invoice_check):,}")

print(
    "Invoices with applied amount exceeding invoice amount: "
    f"{len(over_applied):,}"
)

print("\nFirst 10 Over-Applied Invoices:")

if len(over_applied) > 0:

    print(
        over_applied[
            [
                "invoice_id",
                "invoice_amount",
                "total_applied",
                "excess_applied"
            ]
        ].head(10).to_string(index=False)
    )

    print(
        "\nTotal Excess Applied Amount: "
        f"{over_applied['excess_applied'].sum():,.2f}"
    )

else:
    print("No over-applied invoices found.")


# 5.3 PAYMENT CUSTOMER VS INVOICE CUSTOMER

application_customers = (
    applications
    .merge(
        payments[["payment_id", "customer_id"]],
        on="payment_id",
        how="left"
    )
    .merge(
        invoices[["invoice_id", "customer_id"]],
        on="invoice_id",
        how="left",
        suffixes=("_payment", "_invoice")
    )
)

print("\n3. PAYMENT AND INVOICE CUSTOMER MATCH")

print("Available columns:")
print(application_customers.columns.tolist())

payment_customer_mismatch = (
    application_customers["customer_id_payment"]
    != application_customers["customer_id_invoice"]
).sum()

print(
    f"Customer mismatches: {payment_customer_mismatch:,}"
)


# 5.4 DISPUTE CUSTOMER VS INVOICE CUSTOMER

dispute_customers = disputes.merge(
    invoices[["invoice_id", "customer_id"]],
    on="invoice_id",
    how="left",
    suffixes=("_dispute", "_invoice")
)

dispute_mismatch = (
    dispute_customers["customer_id_dispute"]
    != dispute_customers["customer_id_invoice"]
).sum()

print("\n4. DISPUTE CUSTOMER MATCH")
print(f"Customer mismatches: {dispute_mismatch:,}")


# 5.5 COLLECTION ACTIVITY CUSTOMER VS INVOICE CUSTOMER

activity_customers = activities.merge(
    invoices[["invoice_id", "customer_id"]],
    on="invoice_id",
    how="left",
    suffixes=("_activity", "_invoice")
)

activity_mismatch = (
    activity_customers["customer_id_activity"]
    != activity_customers["customer_id_invoice"]
).sum()

print("\n5. COLLECTION ACTIVITY CUSTOMER MATCH")
print(f"Customer mismatches: {activity_mismatch:,}")


# --------------------------------------------------
# 5.6 INVESTIGATE OVER-APPLIED INVOICES
# --------------------------------------------------

print("\n" + "=" * 70)
print("OVER-APPLIED INVOICE INVESTIGATION")
print("=" * 70)

# Select the first 5 over-applied invoice IDs
sample_invoice_ids = over_applied["invoice_id"].head(5)

# Retrieve all payment applications for those invoices
sample_applications = applications[
    applications["invoice_id"].isin(sample_invoice_ids)
].copy()

# Add payment information
sample_applications = sample_applications.merge(
    payments[
        [
            "payment_id",
            "customer_id",
            "payment_date",
            "payment_amount",
            "unapplied_amount"
        ]
    ],
    on="payment_id",
    how="left"
)

# Display the application-level details
print("\nPayment Applications for First 5 Over-Applied Invoices:")

print(
    sample_applications[
        [
            "invoice_id",
            "payment_id",
            "applied_amount",
            "applied_date",
            "customer_id",
            "payment_date",
            "payment_amount",
            "unapplied_amount"
        ]
    ].sort_values(
        ["invoice_id", "applied_date"]
    ).to_string(index=False)
)


# --------------------------------------------------
# 5.7 INVESTIGATE COMPLETE PAYMENT ALLOCATIONS
# --------------------------------------------------

print("\n" + "=" * 70)
print("COMPLETE PAYMENT ALLOCATION INVESTIGATION")
print("=" * 70)

# Get the payment IDs associated with the first 5 over-applied invoices
sample_payment_ids = sample_applications["payment_id"].unique()

# Retrieve every application belonging to those payments
payment_allocations = applications[
    applications["payment_id"].isin(sample_payment_ids)
].copy()

# Add invoice details
payment_allocations = payment_allocations.merge(
    invoices[
        [
            "invoice_id",
            "customer_id",
            "invoice_date",
            "invoice_amount",
            "currency"
        ]
    ],
    on="invoice_id",
    how="left",
    suffixes=("_application", "_invoice")
)

# Add payment details
payment_allocations = payment_allocations.merge(
    payments[
        [
            "payment_id",
            "customer_id",
            "payment_amount",
            "unapplied_amount",
            "payment_date"
        ]
    ],
    on="payment_id",
    how="left",
    suffixes=("_invoice", "_payment")
)

# Display all invoice allocations for these payments
print("\nAll Invoice Allocations:")

print(
    payment_allocations[
        [
            "payment_id",
            "invoice_id",
            "invoice_amount",
            "applied_amount",
            "payment_amount",
            "customer_id_invoice",
            "customer_id_payment"
        ]
    ].sort_values(
        ["payment_id", "invoice_id"]
    ).to_string(index=False)
)

# Summarize each payment
print("\nPayment Allocation Summary:")

allocation_summary = (
    payment_allocations.groupby("payment_id")
    .agg(
        payment_amount=("payment_amount", "first"),
        total_allocated=("applied_amount", "sum"),
        invoice_count=("invoice_id", "nunique")
    )
    .reset_index()
)

print(allocation_summary.to_string(index=False))


# --------------------------------------------------
# 5.8 OVER-APPLICATION SUMMARY ACROSS ALL PAYMENTS
# --------------------------------------------------

print("\n" + "=" * 70)
print("OVER-APPLICATION SUMMARY ACROSS ALL PAYMENTS")
print("=" * 70)

# Identify which payments are linked to over-applied invoices
over_applied_payment_links = (
    applications[["payment_id", "invoice_id"]]
    .drop_duplicates()
    .merge(
        over_applied[["invoice_id", "excess_applied"]],
        on="invoice_id",
        how="inner"
    )
)

# Count distinct over-applied invoices associated with each payment
payment_exception_summary = (
    over_applied_payment_links
    .groupby("payment_id")
    .agg(
        over_applied_invoice_count=("invoice_id", "nunique")
    )
    .reset_index()
)

# Add payment totals
payment_exception_summary = payment_exception_summary.merge(
    payment_check[
        ["payment_id", "payment_amount", "total_applied", "difference"]
    ],
    on="payment_id",
    how="left"
)

print("\nOverall Exception Summary:")
print(f"Over-applied invoices: {len(over_applied):,}")
print(
    "Distinct payments linked to these invoices: "
    f"{payment_exception_summary['payment_id'].nunique():,}"
)
print(
    "Total excess applied amount: "
    f"${over_applied['excess_applied'].sum():,.2f}"
)

print("\nPayments Linked to Over-Applied Invoices — First 15:")

print(
    payment_exception_summary
    .sort_values(
        "over_applied_invoice_count",
        ascending=False
    )
    .head(15)
    .to_string(index=False)
)


# --------------------------------------------------
# 5.9 DATE VALIDATION
# --------------------------------------------------

print("\n" + "=" * 70)
print("DATE VALIDATION")
print("=" * 70)

# Convert date columns into datetime for validation
date_columns = {
    "customers": ["onboard_date"],
    "invoices": ["invoice_date", "due_date"],
    "payments": ["payment_date"],
    "payment_applications": ["applied_date"],
    "disputes": ["dispute_date", "resolved_date"],
    "collection_activity": [
        "activity_date",
        "promise_to_pay_date"
    ],
    "dim_date": ["date_key"]
}

print("\n1. INVALID DATE CHECKS")

for table, columns in date_columns.items():

    for column in columns:

        original = data[table][column]

        converted = pd.to_datetime(
            original,
            errors="coerce"
        )

        invalid_count = (
            original.notna() & converted.isna()
        ).sum()

        print(
            f"{table}.{column}: "
            f"{invalid_count:,} invalid dates"
        )


# Convert dates in copies for chronological checks
invoices_date = invoices.copy()
payments_date = payments.copy()
applications_date = applications.copy()
disputes_date = disputes.copy()
activities_date = activities.copy()

for column in ["invoice_date", "due_date"]:
    invoices_date[column] = pd.to_datetime(
        invoices_date[column],
        errors="coerce"
    )

payments_date["payment_date"] = pd.to_datetime(
    payments_date["payment_date"],
    errors="coerce"
)

applications_date["applied_date"] = pd.to_datetime(
    applications_date["applied_date"],
    errors="coerce"
)

disputes_date["dispute_date"] = pd.to_datetime(
    disputes_date["dispute_date"],
    errors="coerce"
)

disputes_date["resolved_date"] = pd.to_datetime(
    disputes_date["resolved_date"],
    errors="coerce"
)

activities_date["activity_date"] = pd.to_datetime(
    activities_date["activity_date"],
    errors="coerce"
)

activities_date["promise_to_pay_date"] = pd.to_datetime(
    activities_date["promise_to_pay_date"],
    errors="coerce"
)


# 2. INVOICE DATE CHECK

print("\n2. INVOICE DATE CHECK")

invalid_due_dates = (
    invoices_date["due_date"]
    < invoices_date["invoice_date"]
).sum()

print(
    "Due dates before invoice dates: "
    f"{invalid_due_dates:,}"
)


# 3. PAYMENT APPLICATION DATE CHECK

print("\n3. PAYMENT APPLICATION DATE CHECK")

application_payment_dates = applications_date.merge(
    payments_date[
        ["payment_id", "payment_date"]
    ],
    on="payment_id",
    how="left"
)

early_applications = (
    application_payment_dates["applied_date"]
    < application_payment_dates["payment_date"]
).sum()

print(
    "Applications dated before payment dates: "
    f"{early_applications:,}"
)


# 4. DISPUTE DATE CHECK

print("\n4. DISPUTE DATE CHECK")

dispute_invoice_dates = disputes_date.merge(
    invoices_date[
        ["invoice_id", "invoice_date"]
    ],
    on="invoice_id",
    how="left"
)

early_disputes = (
    dispute_invoice_dates["dispute_date"]
    < dispute_invoice_dates["invoice_date"]
).sum()

resolved_before_dispute = (
    disputes_date["resolved_date"]
    < disputes_date["dispute_date"]
).sum()

print(
    "Disputes before invoice dates: "
    f"{early_disputes:,}"
)

print(
    "Resolution dates before dispute dates: "
    f"{resolved_before_dispute:,}"
)


# 5. COLLECTION ACTIVITY DATE CHECK

print("\n5. COLLECTION ACTIVITY DATE CHECK")

activity_invoice_dates = activities_date.merge(
    invoices_date[
        ["invoice_id", "invoice_date"]
    ],
    on="invoice_id",
    how="left"
)

early_activities = (
    activity_invoice_dates["activity_date"]
    < activity_invoice_dates["invoice_date"]
).sum()

early_promises = (
    activities_date["promise_to_pay_date"]
    < activities_date["activity_date"]
).sum()

print(
    "Collection activities before invoice dates: "
    f"{early_activities:,}"
)

print(
    "Promise dates before activity dates: "
    f"{early_promises:,}"
)

print("\nDATE VALIDATION COMPLETED")


# --------------------------------------------------
# 5.10 FINANCIAL RANGE VALIDATION
# --------------------------------------------------

print("\n" + "=" * 70)
print("FINANCIAL RANGE VALIDATION")
print("=" * 70)

# 1. Invoice amount checks

print("\n1. INVOICE AMOUNT CHECKS")

print(
    "Zero or negative invoice amounts:",
    (invoices["invoice_amount"] <= 0).sum()
)

# 2. Payment amount checks

print("\n2. PAYMENT AMOUNT CHECKS")

print(
    "Zero or negative payment amounts:",
    (payments["payment_amount"] <= 0).sum()
)

print(
    "Negative unapplied amounts:",
    (payments["unapplied_amount"] < 0).sum()
)

# 3. Payment application checks

print("\n3. PAYMENT APPLICATION CHECKS")

print(
    "Zero or negative applied amounts:",
    (applications["applied_amount"] <= 0).sum()
)

# 4. Customer credit limit checks

print("\n4. CUSTOMER CREDIT LIMIT CHECKS")

customers = data["customers"]

print(
    "Negative credit limits:",
    (customers["credit_limit"] < 0).sum()
)

print(
    "Zero credit limits:",
    (customers["credit_limit"] == 0).sum()
)

# 5. Currency validation

print("\n5. CURRENCY VALIDATION")

print("Invoice currencies:")
print(invoices["currency"].value_counts(dropna=False))

print(
    "\nMissing invoice currencies:",
    invoices["currency"].isna().sum()
)

print("\nFINANCIAL RANGE VALIDATION COMPLETED")

# --------------------------------------------------
# 6. COMPLETION
# --------------------------------------------------

print("\n" + "=" * 70)
print("DATA PROFILING AND VALIDATION COMPLETED")
print("=" * 70)
