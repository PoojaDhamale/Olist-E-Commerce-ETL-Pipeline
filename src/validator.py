import pandas as pd

def validate_chunk(df, dataset_name):

    result = {
        "dataset": dataset_name,
        "rows": len(df),
        "valid": True,
        "issues": []
    }

    if df.empty:
        result["valid"] = False
        result["issues"].append("Empty chunk")

    if dataset_name == "olist_customers_dataset.csv":
        result = validate_customers(df, result)

    elif dataset_name == "olist_geolocation_dataset.csv":
        result = validate_geolocation(df, result)

    elif dataset_name == "olist_order_items_dataset.csv":
        result = validate_order_items(df, result)

    elif dataset_name == "olist_order_payments_dataset.csv":
        result = validate_payments(df, result)

    elif dataset_name == "olist_order_reviews_dataset.csv":
        result = validate_reviews(df, result)

    elif dataset_name == "olist_orders_dataset.csv":
        result = validate_orders(df, result)

    elif dataset_name == "olist_products_dataset.csv":
        result = validate_products(df, result)

    elif dataset_name == "olist_sellers_dataset.csv":
        result = validate_sellers(df, result)

    elif dataset_name == "product_category_name_translation.csv":
        result = validate_category_translation(df, result)

    else:
        result["valid"] = False
        result["issues"].append(
            f"No validator defined for {dataset_name}"
        )

    return result


def validate_customers(df, result):

    missing_customer_id = df["customer_id"].isna().sum()

    if missing_customer_id > 0:
        result["valid"] = False
        result["issues"].append(
            f"{missing_customer_id} missing customer_id values"
        )

    missing_unique_id = df["customer_unique_id"].isna().sum()

    if missing_unique_id > 0:
        result["valid"] = False
        result["issues"].append(
            f"{missing_unique_id} missing customer_unique_id values"
        )

    return result

def validate_geolocation(df, result):

    # only catches dupes within this chunk, not across the full file -
    # the unique index in schema.sql is the real guard for that
    duplicate_rows = df.duplicated().sum()

    if duplicate_rows > 0:
        result["issues"].append(
            f"{duplicate_rows} exact duplicate rows found"
        )

    invalid_latitude = (
        ~df["geolocation_lat"].between(-90, 90)
    ).sum()

    if invalid_latitude > 0:
        result["valid"] = False
        result["issues"].append(
            f"{invalid_latitude} invalid latitude values"
        )

    invalid_longitude = (
        ~df["geolocation_lng"].between(-180, 180)
    ).sum()

    if invalid_longitude > 0:
        result["valid"] = False
        result["issues"].append(
            f"{invalid_longitude} invalid longitude values"
        )

    return result

def validate_order_items(df, result):

    negative_price = (
        df["price"] < 0
    ).sum()

    if negative_price > 0:
        result["valid"] = False
        result["issues"].append(
            f"{negative_price} negative price values"
        )

    negative_freight = (
        df["freight_value"] < 0
    ).sum()

    if negative_freight > 0:
        result["valid"] = False
        result["issues"].append(
            f"{negative_freight} negative freight values"
        )

    # chunk-scoped, same caveat as geolocation above
    duplicate_keys = df.duplicated(
        subset=["order_id", "order_item_id"]
    ).sum()

    if duplicate_keys > 0:
        result["issues"].append(
            f"{duplicate_keys} duplicate order-item keys"
        )

    return result


def validate_payments(df, result):

    invalid_installments = (
        df["payment_installments"] <= 0
    ).sum()

    if invalid_installments > 0:
        result["issues"].append(
            f"{invalid_installments} invalid installment values"
        )

    zero_payments = (
        df["payment_value"] == 0
    ).sum()

    if zero_payments > 0:
        result["issues"].append(
            f"{zero_payments} zero payment values"
        )

    negative_payments = (
        df["payment_value"] < 0
    ).sum()

    if negative_payments > 0:
        result["valid"] = False
        result["issues"].append(
            f"{negative_payments} negative payment values"
        )

    # hardcoded against the known Olist payment types - would need updating
    # if the source ever adds a new one
    valid_payment_types = {
        "credit_card",
        "boleto",
        "voucher",
        "debit_card",
        "not_defined"
    }

    invalid_payment_types = (
        ~df["payment_type"].isin(valid_payment_types)
    ).sum()

    if invalid_payment_types > 0:
        result["valid"] = False
        result["issues"].append(
            f"{invalid_payment_types} invalid payment types"
        )

    duplicate_payment_keys = df.duplicated(
        subset=["order_id", "payment_sequential"]
    ).sum()

    if duplicate_payment_keys > 0:
        result["issues"].append(
            f"{duplicate_payment_keys} duplicate payment sequence keys"
        )

    return result


def validate_reviews(df, result):

    invalid_scores = (
        ~df["review_score"].between(1, 5)
    ).sum()

    if invalid_scores > 0:
        result["valid"] = False
        result["issues"].append(
            f"{invalid_scores} invalid review scores"
        )

    duplicate_review_ids = (
        df["review_id"].duplicated()
    ).sum()

    if duplicate_review_ids > 0:
        result["issues"].append(
            f"{duplicate_review_ids} duplicate review IDs"
        )

    # not necessarily wrong on its own, just flagging for visibility
    duplicate_order_reviews = (
        df["order_id"].duplicated()
    ).sum()

    if duplicate_order_reviews > 0:
        result["issues"].append(
            f"{duplicate_order_reviews} duplicate order IDs in reviews"
        )

    return result


def validate_orders(df, result):

    valid_statuses = {
        "delivered",
        "shipped",
        "canceled",
        "unavailable",
        "invoiced",
        "processing",
        "created",
        "approved"
    }

    invalid_statuses = (
        ~df["order_status"].isin(valid_statuses)
    ).sum()

    if invalid_statuses > 0:
        result["valid"] = False
        result["issues"].append(
            f"{invalid_statuses} invalid order statuses"
        )

    delivered_missing_approval = (
        (df["order_status"] == "delivered") &
        (df["order_approved_at"].isna())
    ).sum()

    if delivered_missing_approval > 0:
        result["issues"].append(
            f"{delivered_missing_approval} delivered orders "
            f"missing approval date"
        )

    delivered_missing_carrier = (
        (df["order_status"] == "delivered") &
        (df["order_delivered_carrier_date"].isna())
    ).sum()

    if delivered_missing_carrier > 0:
        result["issues"].append(
            f"{delivered_missing_carrier} delivered orders "
            f"missing carrier date"
        )

    delivered_missing_customer_date = (
        (df["order_status"] == "delivered") &
        (df["order_delivered_customer_date"].isna())
    ).sum()

    if delivered_missing_customer_date > 0:
        result["issues"].append(
            f"{delivered_missing_customer_date} delivered orders "
            f"missing customer delivery date"
        )

    return result


def validate_products(df, result):

    missing_product_id = df["product_id"].isna().sum()

    if missing_product_id > 0:
        result["valid"] = False
        result["issues"].append(
            f"{missing_product_id} missing product IDs"
        )

    dimension_columns = [
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    for col in dimension_columns:

        negative_values = (
            df[col] < 0
        ).sum()

        if negative_values > 0:
            result["valid"] = False
            result["issues"].append(
                f"{negative_values} negative values in {col}"
            )

    negative_photos = (
        df["product_photos_qty"] < 0
    ).sum()

    if negative_photos > 0:
        result["valid"] = False
        result["issues"].append(
            f"{negative_photos} negative photo quantity values"
        )

    missing_category = (
        df["product_category_name"].isna()
    ).sum()

    if missing_category > 0:
        result["issues"].append(
            f"{missing_category} missing product categories"
        )

    return result

def validate_sellers(df, result):

    missing_seller_id = df["seller_id"].isna().sum()

    if missing_seller_id > 0:
        result["valid"] = False
        result["issues"].append(
            f"{missing_seller_id} missing seller IDs"
        )

    invalid_zip = (
        df["seller_zip_code_prefix"] < 0
    ).sum()

    if invalid_zip > 0:
        result["valid"] = False
        result["issues"].append(
            f"{invalid_zip} invalid seller ZIP prefixes"
        )

    duplicate_seller_ids = (
        df["seller_id"].duplicated()
    ).sum()

    if duplicate_seller_ids > 0:
        result["issues"].append(
            f"{duplicate_seller_ids} duplicate seller IDs"
        )

    return result


def validate_category_translation(df, result):

    missing_portuguese = (
        df["product_category_name"].isna()
    ).sum()

    if missing_portuguese > 0:
        result["valid"] = False
        result["issues"].append(
            f"{missing_portuguese} missing Portuguese categories"
        )

    missing_english = (
        df["product_category_name_english"].isna()
    ).sum()

    if missing_english > 0:
        result["valid"] = False
        result["issues"].append(
            f"{missing_english} missing English categories"
        )

    duplicate_categories = (
        df["product_category_name"].duplicated()
    ).sum()

    if duplicate_categories > 0:
        result["issues"].append(
            f"{duplicate_categories} duplicate Portuguese categories"
        )

    return result