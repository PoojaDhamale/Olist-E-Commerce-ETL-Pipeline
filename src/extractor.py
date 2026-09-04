import pandas as pd
from pathlib import Path
RAW_DATA_DIR = Path("data/raw")
CHUNK_SIZE = 10_000
def extract_in_chunks(file_path, chunk_size=CHUNK_SIZE):
    for chunk in pd.read_csv(file_path, chunksize=chunk_size):
        yield chunk
def extract_all_datasets():
    csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))

    if not csv_files:
        print("No CSV files found in data/raw/")
        return

    print(f"Found {len(csv_files)} CSV files.\n")

    for file_path in csv_files:

        print("=" * 60)
        print(f"DATASET: {file_path.name}")
        print("=" * 60)

        total_rows = 0
        batch_number = 0

        for chunk in extract_in_chunks(file_path):

            batch_number += 1
            rows_in_batch = len(chunk)
            total_rows += rows_in_batch

            print(
                f"Batch {batch_number}: "
                f"{rows_in_batch:,} rows"
            )

        print(f"Total rows extracted: {total_rows:,}")
        print()


def main():
    extract_all_datasets()


if __name__ == "__main__":
    main()