
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# REVENUELENS - CLEANED DATA VALIDATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

EXPECTED_DATASETS = {
    "customers": (300, 8),
    "invoices": (30965, 7),
    "payments": (19314, 8),
    "payment_applications": (32184, 5),
    "disputes": (1723, 8),
    "collection_activity": (6698, 8),
    "dim_date": (636, 11),
}

PRIMARY_KEYS = {
    "customers": "customer_id",
    "invoices": "invoice_id",
    "payments": "payment_id",
    "payment_applications": "application_id",
    "disputes": "dispute_id",
    "collection_activity": "activity_id",
    "dim_date": "date_key",
}

DATE_COLUMNS = {
    "customers": ["onboard_date"],
    "invoices": ["invoice_date", "due_date"],
    "payments": ["payment_date"],
    "payment_applications": ["applied_date"],
    "disputes": ["dispute_date", "resolved_date"],
    "collection_activity": ["activity_date", "promise_to_pay_date"],
    "dim_date": ["date_key"],
}

EXPECTED_MISSING = {
    "disputes": {"resolved_date": 746},
    "collection_activity": {"promise_to_pay_date": 4655},
}


def validate_datasets():
    print("=" * 65)
    print("REVENUELENS - CLEANED DATA VALIDATION")
    print("=" * 65)

    all_passed = True
    loaded_data = {}

    for name, expected_shape in EXPECTED_DATASETS.items():
        file_path = PROCESSED_DIR / f"{name}_cleaned.csv"

        print(f"\nVALIDATING: {name}")

        if not file_path.exists():
            print("FAIL: File not found.")
            all_passed = False
            continue

        date_columns = DATE_COLUMNS[name]

        df = pd.read_csv(
            file_path,
            parse_dates=date_columns
        )

        loaded_data[name] = df

        # 1. Row and column count
        actual_shape = df.shape

        if actual_shape == expected_shape:
            print(f"PASS: Shape matches {actual_shape}")
        else:
            print(
                f"FAIL: Expected {expected_shape}, "
                f"found {actual_shape}"
            )
            all_passed = False

        # 2. Primary key validation
        primary_key = PRIMARY_KEYS[name]

        null_keys = df[primary_key].isna().sum()
        duplicate_keys = df[primary_key].duplicated().sum()

        if null_keys == 0 and duplicate_keys == 0:
            print(f"PASS: {primary_key} has no nulls or duplicates")
        else:
            print(
                f"FAIL: {primary_key} nulls={null_keys}, "
                f"duplicates={duplicate_keys}"
            )
            all_passed = False

        # 3. Date type validation
        for column in date_columns:
            if pd.api.types.is_datetime64_any_dtype(df[column]):
                print(f"PASS: {column} is datetime")
            else:
                print(f"FAIL: {column} is not datetime")
                all_passed = False

        # 4. Missing date validation
        expected_missing = EXPECTED_MISSING.get(name, {})

        for column in date_columns:
            expected_nulls = expected_missing.get(column, 0)
            actual_nulls = df[column].isna().sum()

            if actual_nulls == expected_nulls:
                print(
                    f"PASS: {column} missing values = "
                    f"{actual_nulls}"
                )
            else:
                print(
                    f"FAIL: {column} expected {expected_nulls} "
                    f"missing values, found {actual_nulls}"
                )
                all_passed = False

    # --------------------------------------------------
    # EXCEPTION REPORT VALIDATION
    # --------------------------------------------------

    print("\n" + "=" * 65)
    print("INVOICE APPLICATION EXCEPTION VALIDATION")
    print("=" * 65)

    exception_path = (
        PROCESSED_DIR / "invoice_application_exceptions.csv"
    )

    if exception_path.exists():
        exceptions = pd.read_csv(exception_path)

        exception_count = len(exceptions)
        excess_total = round(
            exceptions["excess_applied_amount"].sum(), 2
        )

        print(f"Over-applied invoices: {exception_count}")
        print(f"Total excess amount: ${excess_total:,.2f}")

        if exception_count == 179:
            print("PASS: Exception count matches")
        else:
            print("FAIL: Exception count does not match")
            all_passed = False

        if excess_total == 464743.41:
            print("PASS: Excess amount matches")
        else:
            print("FAIL: Excess amount does not match")
            all_passed = False

    else:
        print("FAIL: Exception report not found")
        all_passed = False

    # --------------------------------------------------
    # FINAL RESULT
    # --------------------------------------------------

    print("\n" + "=" * 65)

    if all_passed:
        print("VALIDATION RESULT: ALL CHECKS PASSED")
    else:
        print("VALIDATION RESULT: SOME CHECKS FAILED")

    print("=" * 65)


if __name__ == "__main__":
    validate_datasets()
