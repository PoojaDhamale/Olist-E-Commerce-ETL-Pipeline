import pandas as pd


def transform_customers(df):
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["customer_city"] = (
        df["customer_city"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["customer_state"] = (
        df["customer_state"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    return df


def transform_geolocation(df):
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["geolocation_city"] = (
        df["geolocation_city"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["geolocation_state"] = (
        df["geolocation_state"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # coerce so bad rows become NaN instead of blowing up the load
    df["geolocation_zip_code_prefix"] = pd.to_numeric(
        df["geolocation_zip_code_prefix"],
        errors="coerce"
    )

    df["geolocation_lat"] = pd.to_numeric(
        df["geolocation_lat"],
        errors="coerce"
    )

    df["geolocation_lng"] = pd.to_numeric(
        df["geolocation_lng"],
        errors="coerce"
    )

    return df


def transform_order_items(df):
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["shipping_limit_date"] = pd.to_datetime(
        df["shipping_limit_date"],
        errors="coerce"
    )

    df["order_item_id"] = pd.to_numeric(
        df["order_item_id"],
        errors="coerce"
    )

    df["price"] = pd.to_numeric(
        df["price"],
        errors="coerce"
    )

    df["freight_value"] = pd.to_numeric(
        df["freight_value"],
        errors="coerce"
    )

    return df


def transform_payments(df):

    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["payment_type"] = (
        df["payment_type"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["payment_sequential"] = pd.to_numeric(
        df["payment_sequential"],
        errors="coerce"
    )

    df["payment_installments"] = pd.to_numeric(
        df["payment_installments"],
        errors="coerce"
    )

    df["payment_value"] = pd.to_numeric(
        df["payment_value"],
        errors="coerce"
    )

    # flags checked later in validator.py / stripped before load in pipeline.py
    df["invalid_installments"] = (
        df["payment_installments"] <= 0
    )

    df["zero_payment_value"] = (
        df["payment_value"] == 0
    )

    return df


def transform_reviews(df):
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["review_comment_title"] = (
        df["review_comment_title"]
        .astype("string")
        .str.strip()
    )

    df["review_comment_message"] = (
        df["review_comment_message"]
        .astype("string")
        .str.strip()
    )

    df["review_score"] = pd.to_numeric(
        df["review_score"],
        errors="coerce"
    )

    df["review_creation_date"] = pd.to_datetime(
        df["review_creation_date"],
        errors="coerce"
    )

    df["review_answer_timestamp"] = pd.to_datetime(
        df["review_answer_timestamp"],
        errors="coerce"
    )

    # review_id isn't unique in the source data - flag instead of dropping,
    # don't want to lose real records over it
    df["duplicate_review_id"] = df["review_id"].duplicated(
        keep=False
    )

    return df


def transform_orders(df):
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["order_status"] = (
        df["order_status"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]

    for col in date_columns:
        df[col] = pd.to_datetime(
            df[col],
            errors="coerce"
        )

    # delivered orders that are missing a date somewhere in the lifecycle
    df["missing_approval_after_delivery"] = (
        (df["order_status"] == "delivered") &
        (df["order_approved_at"].isna())
    )

    df["missing_carrier_after_delivery"] = (
        (df["order_status"] == "delivered") &
        (df["order_delivered_carrier_date"].isna())
    )

    df["missing_delivery_after_delivered"] = (
        (df["order_status"] == "delivered") &
        (df["order_delivered_customer_date"].isna())
    )

    return df


def transform_products(df):
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    # source csv has these misspelled
    df = df.rename(columns={
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length"
    })

    numeric_columns = [
        "product_name_length",
        "product_description_length",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df["product_category_name"] = (
        df["product_category_name"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    return df


def transform_sellers(df):

    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["seller_city"] = (
        df["seller_city"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["seller_state"] = (
        df["seller_state"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    df["seller_zip_code_prefix"] = pd.to_numeric(
        df["seller_zip_code_prefix"],
        errors="coerce"
    )

    return df


def transform_category_translation(df):

    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df["product_category_name"] = (
        df["product_category_name"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    df["product_category_name_english"] = (
        df["product_category_name_english"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    return df