
from pathlib import Path
import pandas as pd


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = (
    ROOT_DIR
    / "data"
    / "raw"
    / "vista_source"
    / "Vista-AR-Project-main"
    / "data"
)

PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"


# ============================================================
# 2. DATASET CONFIGURATION
# ============================================================

files = {
    "customers": "customers.csv",
    "invoices": "invoices.csv",
    "payments": "payments.csv",
    "payment_applications": "payment_applications.csv",
    "disputes": "disputes.csv",
    "collection_activity": "collection_activity.csv",
    "dim_date": "dim_date.csv"
}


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


# ============================================================
# 3. LOAD ORIGINAL DATASETS
# ============================================================

data = {}

print("=" * 65)
print("REVENUELENS - DATA CLEANING")
print("=" * 65)

for table_name, file_name in files.items():

    file_path = RAW_DATA_DIR / file_name

    data[table_name] = pd.read_csv(file_path)

    print(
        f"Loaded {table_name}: "
        f"{len(data[table_name])} rows"
    )


# ============================================================
# 4. CLEAN TEXT COLUMNS
# ============================================================

print("\n1. TEXT CLEANING")
print("-" * 65)

for table_name, df in data.items():

    cleaned_columns = []

    for column in df.columns:

        if pd.api.types.is_string_dtype(df[column]):

            df[column] = df[column].str.strip()

            cleaned_columns.append(column)

    print(
        f"{table_name}: "
        f"{len(cleaned_columns)} text columns processed"
    )


# ============================================================
# 5. CONVERT DATE COLUMNS
# ============================================================

print("\n2. DATE CONVERSION")
print("-" * 65)

for table_name, columns in date_columns.items():

    df = data[table_name]

    for column in columns:

        original_values = df[column]

        converted_dates = pd.to_datetime(
            original_values,
            errors="coerce"
        )

        unexpected_invalid = (
            original_values.notna()
            & converted_dates.isna()
        )

        invalid_count = unexpected_invalid.sum()

        if invalid_count > 0:

            raise ValueError(
                f"Unexpected invalid dates found in "
                f"{table_name}.{column}: {invalid_count}"
            )

        df[column] = converted_dates

        print(
            f"{table_name}.{column}: "
            f"converted successfully | "
            f"Missing values preserved: "
            f"{df[column].isna().sum()}"
        )


# ============================================================
# 6. CREATE PROCESSED DATA DIRECTORY
# ============================================================

PROCESSED_DATA_DIR.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# 7. EXPORT CLEANED DATASETS
# ============================================================

print("\n3. EXPORT CLEANED DATASETS")
print("-" * 65)

for table_name, df in data.items():

    output_path = (
        PROCESSED_DATA_DIR
        / f"{table_name}_cleaned.csv"
    )

    df.to_csv(
        output_path,
        index=False,
        date_format="%Y-%m-%d"
    )

    print(
        f"Saved: {output_path.name} | "
        f"Rows: {len(df)} | "
        f"Columns: {len(df.columns)}"
    )


# ============================================================
# 8. IDENTIFY OVER-APPLIED INVOICES
# ============================================================

print("\n4. INVOICE APPLICATION EXCEPTION REPORT")
print("-" * 65)

invoices = data["invoices"]

applications = data["payment_applications"]

application_totals = (
    applications
    .groupby("invoice_id", as_index=False)
    ["applied_amount"]
    .sum()
)

invoice_analysis = invoices[
    ["invoice_id", "customer_id", "invoice_amount"]
].merge(
    application_totals,
    on="invoice_id",
    how="left"
)

invoice_analysis["applied_amount"] = (
    invoice_analysis["applied_amount"].fillna(0)
)

invoice_analysis["excess_applied_amount"] = (
    invoice_analysis["applied_amount"]
    - invoice_analysis["invoice_amount"]
).round(2)

exception_report = invoice_analysis[
    invoice_analysis["excess_applied_amount"] > 0.01
].copy()

exception_report = exception_report.sort_values(
    by="excess_applied_amount",
    ascending=False
)

exception_path = (
    PROCESSED_DATA_DIR
    / "invoice_application_exceptions.csv"
)

exception_report.to_csv(
    exception_path,
    index=False
)

print(
    "Over-applied invoices:",
    len(exception_report)
)

print(
    "Total excess applied amount: $",
    f"{exception_report['excess_applied_amount'].sum():,.2f}"
)

print(
    "Exception report saved:",
    exception_path.name
)


# ============================================================
# 9. FINAL VALIDATION
# ============================================================

print("\n5. FINAL VALIDATION")
print("-" * 65)

for table_name, df in data.items():

    print(
        f"{table_name}: "
        f"{len(df)} rows | "
        f"{len(df.columns)} columns"
    )

print("\n" + "=" * 65)
print("DATA CLEANING COMPLETED")
print("Original CSV files were not modified.")
print("Cleaned datasets saved in data/processed.")
print("=" * 65)
