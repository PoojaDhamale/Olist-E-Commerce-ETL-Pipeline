import pandas as pd

from transformer import (
    transform_customers,
    transform_geolocation,
    transform_orders,
    transform_payments,
    transform_products,
)


def test_transform_customers_standardizes_city_and_state():
    df = pd.DataFrame({
        "customer_id": ["c1"],
        "customer_unique_id": ["u1"],
        "customer_city": ["  Sao Paulo "],
        "customer_state": [" sp "],
    })

    result = transform_customers(df)

    assert result["customer_city"].iloc[0] == "sao paulo"
    assert result["customer_state"].iloc[0] == "SP"


def test_transform_orders_flags_delivered_missing_dates():
    # delivered but approval/carrier/customer dates never got recorded
    df = pd.DataFrame({
        "order_status": ["delivered"],
        "order_purchase_timestamp": ["2018-01-01"],
        "order_approved_at": [None],
        "order_delivered_carrier_date": [None],
        "order_delivered_customer_date": [None],
        "order_estimated_delivery_date": ["2018-01-10"],
    })

    result = transform_orders(df)

    assert result["missing_approval_after_delivery"].iloc[0] == True
    assert result["missing_carrier_after_delivery"].iloc[0] == True
    assert result["missing_delivery_after_delivered"].iloc[0] == True


def test_transform_orders_no_flags_when_dates_present():
    df = pd.DataFrame({
        "order_status": ["delivered"],
        "order_purchase_timestamp": ["2018-01-01"],
        "order_approved_at": ["2018-01-02"],
        "order_delivered_carrier_date": ["2018-01-03"],
        "order_delivered_customer_date": ["2018-01-05"],
        "order_estimated_delivery_date": ["2018-01-10"],
    })

    result = transform_orders(df)

    assert result["missing_approval_after_delivery"].iloc[0] == False
    assert result["missing_carrier_after_delivery"].iloc[0] == False
    assert result["missing_delivery_after_delivered"].iloc[0] == False


def test_transform_orders_not_flagged_if_status_isnt_delivered():
    # a shipped order missing a customer delivery date is normal, not an issue
    df = pd.DataFrame({
        "order_status": ["shipped"],
        "order_purchase_timestamp": ["2018-01-01"],
        "order_approved_at": ["2018-01-02"],
        "order_delivered_carrier_date": ["2018-01-03"],
        "order_delivered_customer_date": [None],
        "order_estimated_delivery_date": ["2018-01-10"],
    })

    result = transform_orders(df)

    assert result["missing_delivery_after_delivered"].iloc[0] == False


def test_transform_payments_flags_invalid_installments_and_zero_value():
    df = pd.DataFrame({
        "order_id": ["o1", "o2"],
        "payment_sequential": [1, 1],
        "payment_type": ["credit_card", "voucher"],
        "payment_installments": [0, 3],
        "payment_value": [50.0, 0.0],
    })

    result = transform_payments(df)

    assert result["invalid_installments"].tolist() == [True, False]
    assert result["zero_payment_value"].tolist() == [False, True]


def test_transform_products_renames_misspelled_source_columns():
    df = pd.DataFrame({
        "product_id": ["p1"],
        "product_category_name": ["eletronicos"],
        "product_name_lenght": [40],
        "product_description_lenght": [200],
        "product_photos_qty": [2],
        "product_weight_g": [500],
        "product_length_cm": [10],
        "product_height_cm": [5],
        "product_width_cm": [8],
    })

    result = transform_products(df)

    assert "product_name_length" in result.columns
    assert "product_description_length" in result.columns
    assert "product_name_lenght" not in result.columns


def test_transform_geolocation_coerces_bad_values_to_nan():
    # a corrupted row shouldn't crash the pipeline, just get flagged as NaN
    df = pd.DataFrame({
        "geolocation_zip_code_prefix": ["01310", "not_a_zip"],
        "geolocation_lat": [-23.5, "garbage"],
        "geolocation_lng": [-46.6, -46.6],
        "geolocation_city": ["sao paulo", "sao paulo"],
        "geolocation_state": ["sp", "sp"],
    })

    result = transform_geolocation(df)

    assert pd.isna(result["geolocation_lat"].iloc[1])
    assert pd.isna(result["geolocation_zip_code_prefix"].iloc[1])