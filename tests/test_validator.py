import pandas as pd

from validator import (
    validate_chunk,
    validate_customers,
    validate_geolocation,
    validate_orders,
    validate_payments,
)


def make_result():
    return {"dataset": "test", "rows": 0, "valid": True, "issues": []}


def test_validate_customers_flags_missing_ids():
    df = pd.DataFrame({
        "customer_id": ["c1", None],
        "customer_unique_id": ["u1", "u2"],
    })

    result = validate_customers(df, make_result())

    assert result["valid"] is False
    assert "1 missing customer_id values" in result["issues"]


def test_validate_geolocation_flags_out_of_range_lat_lng():
    df = pd.DataFrame({
        "geolocation_lat": [-23.5, 500],   # 500 is out of range
        "geolocation_lng": [-46.6, -46.6],
    })

    result = validate_geolocation(df, make_result())

    assert result["valid"] is False
    assert any("invalid latitude" in issue for issue in result["issues"])


def test_validate_geolocation_passes_valid_coordinates():
    df = pd.DataFrame({
        "geolocation_lat": [-23.5, 10.0],
        "geolocation_lng": [-46.6, 20.0],
    })

    result = validate_geolocation(df, make_result())

    assert result["valid"] is True


def test_validate_payments_flags_unknown_payment_type():
    df = pd.DataFrame({
        "order_id": ["o1"],
        "payment_sequential": [1],
        "payment_type": ["bitcoin"],  # not a real Olist payment type
        "payment_installments": [1],
        "payment_value": [50.0],
    })

    result = validate_payments(df, make_result())

    assert result["valid"] is False
    assert any("invalid payment types" in issue for issue in result["issues"])


def test_validate_payments_negative_value_marks_invalid():
    df = pd.DataFrame({
        "order_id": ["o1"],
        "payment_sequential": [1],
        "payment_type": ["credit_card"],
        "payment_installments": [1],
        "payment_value": [-10.0],
    })

    result = validate_payments(df, make_result())

    assert result["valid"] is False


def test_validate_orders_flags_unknown_status():
    df = pd.DataFrame({
        "order_status": ["teleported"],
        "order_approved_at": ["2018-01-01"],
        "order_delivered_carrier_date": ["2018-01-02"],
        "order_delivered_customer_date": ["2018-01-03"],
    })

    result = validate_orders(df, make_result())

    assert result["valid"] is False
    assert any("invalid order statuses" in issue for issue in result["issues"])


def test_validate_chunk_flags_empty_dataframe():
    df = pd.DataFrame(columns=["customer_id", "customer_unique_id"])

    result = validate_chunk(df, "olist_customers_dataset.csv")

    assert result["valid"] is False
    assert "Empty chunk" in result["issues"]


def test_validate_chunk_unknown_dataset_name():
    df = pd.DataFrame({"some_column": [1, 2, 3]})

    result = validate_chunk(df, "not_a_real_dataset.csv")

    assert result["valid"] is False
    assert "No validator defined for not_a_real_dataset.csv" in result["issues"]