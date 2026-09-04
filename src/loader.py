import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, MetaData
from sqlalchemy.engine import URL
from sqlalchemy.dialects.postgresql import insert

load_dotenv()

DATABASE_URL = URL.create(
    "postgresql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(
    DATABASE_URL,
    echo=False
)

DB_BATCH_SIZE = 1_000

def load_chunk(df, table_name):

    if df.empty:
        return 0, 0

   

    metadata = MetaData()

    metadata.reflect(
        bind=engine,
        schema="public",
        only=[table_name]
    )

    table = metadata.tables[f"public.{table_name}"]


    total_inserted_rows = 0
    total_duplicate_rows = 0

   

    with engine.begin() as connection:

      

        for start in range(
            0,
            len(df),
            DB_BATCH_SIZE
        ):

            end = min(
                start + DB_BATCH_SIZE,
                len(df)
            )

            db_batch = df.iloc[start:end].copy()

            
            

            db_batch = db_batch.astype(object)

            db_batch = db_batch.where(
                db_batch.notna(),
                None
            )

            
            
            records = db_batch.to_dict(
                orient="records"
            )

            

            stmt = insert(table).values(records)

            stmt = stmt.on_conflict_do_nothing()

            
            try:

                result = connection.execute(stmt)

            except Exception as e:

                print()
                print("=" * 70)
                print("DATABASE LOAD ERROR")
                print("=" * 70)

                print(
                    f"Table       : {table_name}"
                )

                print(
                    f"Rows        : "
                    f"{start + 1:,} - {end:,}"
                )

                print(
                    f"Batch size  : "
                    f"{len(db_batch):,}"
                )

                print(
                    f"Error type  : "
                    f"{type(e).__name__}"
                )

                if hasattr(e, "orig") and e.orig is not None:

                    print(
                        f"PostgreSQL  : "
                        f"{e.orig}"
                    )

                else:

                    print(
                        f"Error       : "
                        f"{e}"
                    )

                print("=" * 70)
                print()

                raise RuntimeError(
                    "Database insertion failed. "
                    "See DATABASE LOAD ERROR above."
                ) from None

            
            inserted_rows = result.rowcount

           

            duplicate_rows = (
                len(db_batch)
                - inserted_rows
            )

            total_inserted_rows += inserted_rows
            total_duplicate_rows += duplicate_rows

   

    print(
        f"Loaded "
        f"{total_inserted_rows:,} rows into "
        f"{table_name} "
        f"({total_duplicate_rows:,} duplicates skipped)"
    )

    return (
        total_inserted_rows,
        total_duplicate_rows
    )