import pandas as pd
from pathlib import Path
RAW_DATA_DIR = Path("data/raw")


def profile_dataset(file_path):

    df = pd.read_csv(file_path)

    print("\n" + "=" * 60)
    print(f"DATASET: {file_path.name}")
    print("=" * 60)

    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    print("\nColumns:")
    for column in df.columns:
        print(f"  - {column}")

    print("\nData Types:")
    print(df.dtypes)

    print("\nMissing Values:")
    missing = df.isnull().sum()
    print(missing[missing > 0])

    print(f"\nDuplicate Rows: {df.duplicated().sum()}")


def main():

    csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))

    if not csv_files:
        print("No CSV files found in data/raw/")
        return

    print(f"Found {len(csv_files)} CSV files.")

    for file_path in csv_files:
        profile_dataset(file_path)


if __name__ == "__main__":
    main()