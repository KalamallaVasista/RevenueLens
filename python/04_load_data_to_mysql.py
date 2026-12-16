
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
from getpass import getpass

# --------------------------------------------------
# REVENUELENS - PYTHON TO MYSQL ETL
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

USERNAME = "root"
HOST = "127.0.0.1"
PORT = 3306
DATABASE = "revenuelens_db"

# Parent tables first, child tables afterwards
TABLES = [
    "customers",
    "dim_date",
    "invoices",
    "payments",
    "payment_applications",
    "disputes",
    "collection_activity"
]

EXPECTED_ROWS = {
    "customers": 300,
    "dim_date": 636,
    "invoices": 30965,
    "payments": 19314,
    "payment_applications": 32184,
    "disputes": 1723,
    "collection_activity": 6698
}

DATE_COLUMNS = {
    "customers": ["onboard_date"],
    "dim_date": ["date_key"],
    "invoices": ["invoice_date", "due_date"],
    "payments": ["payment_date"],
    "payment_applications": ["applied_date"],
    "disputes": ["dispute_date", "resolved_date"],
    "collection_activity": [
        "activity_date",
        "promise_to_pay_date"
    ]
}

print("=" * 65)
print("REVENUELENS - MYSQL DATA LOADING")
print("=" * 65)

password = quote_plus(getpass("Enter MySQL password: "))

connection_url = (
    f"mysql+pymysql://{USERNAME}:{password}"
    f"@{HOST}:{PORT}/{DATABASE}"
)

engine = create_engine(
    connection_url,
    connect_args={"connect_timeout": 10}
)

try:
    # --------------------------------------------------
    # 1. CHECK CONNECTION
    # --------------------------------------------------

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    print("\nPASS: Connected to revenuelens_db")

    # --------------------------------------------------
    # 2. VERIFY ALL TABLES ARE EMPTY
    # --------------------------------------------------

    with engine.connect() as connection:
        for table_name in TABLES:

            count = connection.execute(
                text(f"SELECT COUNT(*) FROM `{table_name}`")
            ).scalar()

            print(f"{table_name}: {count} existing rows")

            if count != 0:
                raise RuntimeError(
                    f"Table {table_name} is not empty. "
                    "Loading stopped to prevent duplicates."
                )

    print("\nPASS: All destination tables are empty.")

    # --------------------------------------------------
    # 3. LOAD ALL CSV FILES IN ONE TRANSACTION
    # --------------------------------------------------

    with engine.begin() as connection:

        for table_name in TABLES:

            file_path = (
                PROCESSED_DIR / f"{table_name}_cleaned.csv"
            )

            print(f"\nLoading: {table_name}")

            if not file_path.exists():
                raise FileNotFoundError(
                    f"File not found: {file_path}"
                )

            df = pd.read_csv(file_path)

            expected_rows = EXPECTED_ROWS[table_name]

            if len(df) != expected_rows:
                raise ValueError(
                    f"{table_name}: Expected {expected_rows} "
                    f"rows, found {len(df)}"
                )

            # Convert dates while preserving missing values
            for column in DATE_COLUMNS[table_name]:
                df[column] = pd.to_datetime(
                    df[column],
                    errors="raise"
                ).dt.date

            # Insert into existing tables.
            # Never replace the table structure.
            df.to_sql(
                name=table_name,
                con=connection,
                if_exists="append",
                index=False,
                chunksize=1000,
                method=None
            )

            print(
                f"PASS: {table_name} - "
                f"{len(df):,} records inserted"
            )

        # --------------------------------------------------
        # 4. VERIFY ROW COUNTS BEFORE COMMIT
        # --------------------------------------------------

        print("\n" + "=" * 65)
        print("VERIFYING MYSQL ROW COUNTS")
        print("=" * 65)

        for table_name in TABLES:

            actual_count = connection.execute(
                text(f"SELECT COUNT(*) FROM `{table_name}`")
            ).scalar()

            expected_count = EXPECTED_ROWS[table_name]

            print(
                f"{table_name}: {actual_count:,} / "
                f"{expected_count:,}"
            )

            if actual_count != expected_count:
                raise ValueError(
                    f"Row count mismatch in {table_name}"
                )

    # Transaction committed successfully
    print("\n" + "=" * 65)
    print("ALL SEVEN DATASETS LOADED SUCCESSFULLY!")
    print("TOTAL RECORDS: 81,820")
    print("=" * 65)

except Exception as error:

    print("\n" + "=" * 65)
    print("DATA LOADING FAILED")
    print(f"Error: {type(error).__name__}: {error}")
    print("=" * 65)
    print("Any uncommitted inserts were rolled back.")

    raise

finally:
    engine.dispose()
