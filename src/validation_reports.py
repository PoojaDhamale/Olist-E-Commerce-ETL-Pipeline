import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

DATABASE_URL = URL.create(
    "postgresql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=os.getenv("DB_PORT"),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(DATABASE_URL)
def generate_orders_report():
    
    checks = []

    with engine.connect() as connection:

        total_orders = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders;
            """)
        ).scalar()


        missing_order_id = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE order_id IS NULL;
            """)
        ).scalar()

        checks.append({
            "check": "Missing order_id",
            "count": missing_order_id,
            "status": "PASS" if missing_order_id == 0 else "WARNING"
        })
        missing_customer_id = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE customer_id IS NULL;
            """)
        ).scalar()

        checks.append({
            "check": "Missing customer_id",
            "count": missing_customer_id,
            "status": "PASS" if missing_customer_id == 0 else "WARNING"
        })

       
        missing_status = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE order_status IS NULL;
            """)
        ).scalar()

        checks.append({
            "check": "Missing order_status",
            "count": missing_status,
            "status": "PASS" if missing_status == 0 else "WARNING"
        })

       
        carrier_before_purchase = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE order_delivered_carrier_date IS NOT NULL
                  AND order_purchase_timestamp IS NOT NULL
                  AND order_delivered_carrier_date
                      < order_purchase_timestamp;
            """)
        ).scalar()

        checks.append({
            "check": "Carrier date before purchase date",
            "count": carrier_before_purchase,
            "status": (
                "PASS"
                if carrier_before_purchase == 0
                else "WARNING"
            )
        })

 

        delivered_missing_customer_date = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE order_status = 'delivered'
                  AND order_delivered_customer_date IS NULL;
            """)
        ).scalar()

        checks.append({
            "check": "Delivered orders missing customer delivery date",
            "count": delivered_missing_customer_date,
            "status": (
                "PASS"
                if delivered_missing_customer_date == 0
                else "WARNING"
            )
        })

        
        delivered_missing_carrier_date = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE order_status = 'delivered'
                  AND order_delivered_carrier_date IS NULL;
            """)
        ).scalar()

        checks.append({
            "check": "Delivered orders missing carrier date",
            "count": delivered_missing_carrier_date,
            "status": (
                "PASS"
                if delivered_missing_carrier_date == 0
                else "WARNING"
            )
        })

        
        delivered_missing_approval = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE order_status = 'delivered'
                  AND order_approved_at IS NULL;
            """)
        ).scalar()

        checks.append({
            "check": "Delivered orders missing approval date",
            "count": delivered_missing_approval,
            "status": (
                "PASS"
                if delivered_missing_approval == 0
                else "WARNING"
            )
        })

        

        canceled_with_delivery = connection.execute(
            text("""
                SELECT COUNT(*)
                FROM olist_orders
                WHERE order_status = 'canceled'
                  AND order_delivered_customer_date IS NOT NULL;
            """)
        ).scalar()

        checks.append({
            "check": "Canceled orders with delivery date",
            "count": canceled_with_delivery,
            "status": (
                "PASS"
                if canceled_with_delivery == 0
                else "REVIEW"
            )
        })


    print()
    print("=" * 75)
    print("              DATA QUALITY VALIDATION REPORT")
    print("=" * 75)

    print()
    print("Dataset       : olist_orders")
    print(f"Total Records : {total_orders:,}")

    print()
    print("-" * 75)

    print(
        f"{'Validation Check':55}"
        f"{'Records':>10}  "
        f"{'Status':>10}"
    )

    print("-" * 75)

    for check in checks:

        print(
            f"{check['check'][:55]:55}"
            f"{check['count']:>10,}  "
            f"{check['status']:>10}"
        )

    print("-" * 75)

    

    warnings = sum(
        1
        for check in checks
        if check["status"] == "WARNING"
    )

    reviews = sum(
        1
        for check in checks
        if check["status"] == "REVIEW"
    )

    print()

    if warnings == 0 and reviews == 0:
        print("Overall Status : PASS")
    else:
        print(
            f"Overall Status : REVIEW "
            f"({warnings} warning checks, "
            f"{reviews} review checks)"
        )

    print()
    print("Note:")
    print(
        "Data-quality anomalies are retained in the database."
    )
    print(
        "The ETL pipeline does not silently delete or modify "
        "source records."
    )

    print()
    print("=" * 75)


if __name__ == "__main__":
    generate_orders_report()