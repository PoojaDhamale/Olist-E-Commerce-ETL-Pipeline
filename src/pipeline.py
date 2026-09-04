import re
from pathlib import Path

from extractor import extract_in_chunks

from transformer import (
    transform_customers,
    transform_geolocation,
    transform_order_items,
    transform_payments,
    transform_reviews,
    transform_orders,
    transform_products,
    transform_sellers,
    transform_category_translation,
)

from validator import validate_chunk
from loader import load_chunk



RAW_DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "raw"
)

CHUNK_SIZE = 10_000


TRANSFORM_FUNCTIONS = {
    "olist_customers_dataset.csv": transform_customers,
    "olist_geolocation_dataset.csv": transform_geolocation,
    "olist_order_items_dataset.csv": transform_order_items,
    "olist_order_payments_dataset.csv": transform_payments,
    "olist_order_reviews_dataset.csv": transform_reviews,
    "olist_orders_dataset.csv": transform_orders,
    "olist_products_dataset.csv": transform_products,
    "olist_sellers_dataset.csv": transform_sellers,
    "product_category_name_translation.csv": (
        transform_category_translation
    ),
}


TABLE_NAMES = {
    "olist_customers_dataset.csv": "olist_customers",
    "olist_geolocation_dataset.csv": "olist_geolocation",
    "olist_order_items_dataset.csv": "olist_order_items",
    "olist_order_payments_dataset.csv": "olist_order_payments",
    "olist_order_reviews_dataset.csv": "olist_order_reviews",
    "olist_orders_dataset.csv": "olist_orders",
    "olist_products_dataset.csv": "olist_products",
    "olist_sellers_dataset.csv": "olist_sellers",
    "product_category_name_translation.csv": (
        "product_category_name_translation"
    ),
}

VALIDATION_ONLY_COLUMNS = {

    "olist_order_payments_dataset.csv": [
        "invalid_installments",
        "zero_payment_value",
    ],

    "olist_order_reviews_dataset.csv": [
        "duplicate_review_id",
    ],

    "olist_orders_dataset.csv": [
        "missing_carrier_after_delivery",
        "missing_approval_after_delivery",
        "missing_delivery_after_delivered",
    ],
}


# validator.py issue strings are expected to lead with a count, e.g.
# "5 missing customer_id values" - pulled out with regex instead of
# assuming split()[0] is always a clean int
def extract_issue_count(issue):

    match = re.match(r"^(\d+)", issue)

    if match:
        return int(match.group(1))

    return 1


def process_dataset(file_path):
    

    dataset_name = file_path.name

    print("=" * 60)
    print(f"PROCESSING: {dataset_name}")
    print("=" * 60)

    transform_function = TRANSFORM_FUNCTIONS.get(dataset_name)

    if transform_function is None:
        print(
            f"No transformation function for {dataset_name}"
        )
        return


    table_name = TABLE_NAMES.get(dataset_name)

    if table_name is None:
        print(
            f"No database table mapping for {dataset_name}"
        )
        return



    total_rows = 0
    total_issue_count = 0

    total_inserted_rows = 0
    total_duplicate_rows = 0

    batches_with_warnings = 0
    batch_number = 0

  
    
    for chunk in extract_in_chunks(
        file_path,
        chunk_size=CHUNK_SIZE
    ):

        batch_number += 1

    

        transformed_chunk = transform_function(chunk)

        rows = len(transformed_chunk)

        total_rows += rows

   

        validation_result = validate_chunk(
            transformed_chunk,
            dataset_name
        )

        issues = validation_result["issues"]

        if issues:
            batches_with_warnings += 1


        for issue in issues:
            total_issue_count += extract_issue_count(issue)

        

        load_chunk_df = transformed_chunk.copy()



        validation_columns = VALIDATION_ONLY_COLUMNS.get(
            dataset_name,
            []
        )

        if validation_columns:

            load_chunk_df = load_chunk_df.drop(
                columns=validation_columns,
                errors="ignore"
            )


        inserted_rows, duplicate_rows = load_chunk(
            load_chunk_df,
            table_name
        )

        total_inserted_rows += inserted_rows
        total_duplicate_rows += duplicate_rows


        print(
            f"Batch {batch_number}: "
            f"{rows:,} rows transformed"
        )


        if validation_result["valid"]:
            print("Validation: PASS")
        else:
            print("Validation: FAILED")

        

        if issues:

            print("Warnings:")

            for issue in issues:
                print(f"  - {issue}")


        print(
            f"Database: "
            f"{inserted_rows:,} inserted, "
            f"{duplicate_rows:,} duplicates skipped"
        )

        print()

    
    print("-" * 60)

    print(
        f"Total rows processed: "
        f"{total_rows:,}"
    )

    print(
        f"Total batches processed: "
        f"{batch_number:,}"
    )

    print(
        f"Batches with warnings: "
        f"{batches_with_warnings:,}"
    )

    print(
        f"Total rows inserted: "
        f"{total_inserted_rows:,}"
    )

    print(
        f"Total duplicates skipped: "
        f"{total_duplicate_rows:,}"
    )


    if total_issue_count == 0:

        print("Overall validation: PASS")

    else:

        print(
            f"Total validation warnings: "
            f"{total_issue_count:,}"
        )

    print()



def run_pipeline():
    
    csv_files = sorted(
        RAW_DATA_DIR.glob("*.csv")
    )

    if not csv_files:

        print(
            "No CSV files found in data/raw/"
        )

        return

    print(
        f"Found {len(csv_files)} CSV files.\n"
    )

    for file_path in csv_files:

        process_dataset(file_path)



if __name__ == "__main__":
    run_pipeline()