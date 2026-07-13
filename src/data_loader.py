"""Data loading, derived columns and the shared sidebar filter block."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.config import DATA_PATH

DATE_COLS = ["order_date", "promised_delivery_date", "actual_delivery_date"]


def load_purchase_orders(path=DATA_PATH) -> pd.DataFrame:
    """Load the PO dataset and add derived columns. Pure function (testable)."""
    df = pd.read_csv(path, parse_dates=DATE_COLS)
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    df["year"] = df["order_date"].dt.year
    df["delay_days"] = (df["actual_delivery_date"] - df["promised_delivery_date"]).dt.days
    df["on_time"] = df["delay_days"] <= 0
    return df


@st.cache_data(show_spinner="Loading purchase orders...")
def get_data() -> pd.DataFrame:
    return load_purchase_orders()


def render_sidebar_filters(df: pd.DataFrame, key_prefix: str = "flt") -> pd.DataFrame:
    """Render the global sidebar filters and return the filtered frame.

    Used by every page so filtering behaves identically across the app.
    """
    st.sidebar.header("Filters")

    min_d, max_d = df["order_date"].min().date(), df["order_date"].max().date()
    date_range = st.sidebar.date_input(
        "Order date range",
        value=(min_d, max_d),
        min_value=min_d,
        max_value=max_d,
        key=f"{key_prefix}_dates",
    )

    categories = st.sidebar.multiselect(
        "Category",
        options=sorted(df["category"].unique()),
        key=f"{key_prefix}_cat",
    )
    business_units = st.sidebar.multiselect(
        "Business unit",
        options=sorted(df["business_unit"].unique()),
        key=f"{key_prefix}_bu",
    )
    suppliers = st.sidebar.multiselect(
        "Supplier",
        options=sorted(df["supplier_name"].unique()),
        key=f"{key_prefix}_sup",
    )

    out = df
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
        out = out[(out["order_date"] >= start) & (out["order_date"] <= end)]
    if categories:
        out = out[out["category"].isin(categories)]
    if business_units:
        out = out[out["business_unit"].isin(business_units)]
    if suppliers:
        out = out[out["supplier_name"].isin(suppliers)]

    st.sidebar.caption(
        f"{len(out):,} of {len(df):,} PO lines selected"
    )
    return out
