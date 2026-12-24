"""Streamlit dashboard for sales stored in sales.db."""

import sqlite3
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "sales.db"

NUMERIC_COLUMNS = [
    "Units Sold",
    "Unit Price",
    "Unit Cost",
    "Total Revenue",
    "Total Cost",
    "Total Profit",
]

REGION_TRANSLATIONS = {
    "Sub-Saharan Africa": "Африка южнее Сахары",
    "Europe": "Европа",
    "Asia": "Азия",
    "Australia and Oceania": "Австралия и Океания",
    "Middle East and North Africa": "Ближний Восток и Северная Африка",
    "Central America and the Caribbean": "Центральная Америка и Карибы",
    "North America": "Северная Америка",
}

CHANNEL_TRANSLATIONS = {
    "Online": "Онлайн",
    "Offline": "Офлайн",
}

ITEM_TYPE_TRANSLATIONS = {
    "Baby Food": "Детское питание",
    "Beverages": "Напитки",
    "Cereal": "Хлопья",
    "Clothes": "Одежда",
    "Cosmetics": "Косметика",
    "Fruits": "Фрукты",
    "Household": "Товары для дома",
    "Office Supplies": "Канцтовары",
    "Personal Care": "Личная гигиена",
    "Snacks": "Снеки",
    "Vegetables": "Овощи",
    "Meat": "Мясо",
    "Dairy": "Молочные продукты",
    "Seafood": "Морепродукты",
}


@st.cache_data
def load_sales() -> pd.DataFrame:
    with sqlite3.connect(DB_PATH) as connection:
        df = pd.read_sql_query("SELECT * FROM sales", connection)
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["Region"] = df["Region"].replace(REGION_TRANSLATIONS)
    df["Sales Channel"] = df["Sales Channel"].replace(CHANNEL_TRANSLATIONS)
    df["Item Type"] = df["Item Type"].replace(ITEM_TYPE_TRANSLATIONS)
    return df


def apply_filters(
    df: pd.DataFrame,
    item_types: list[str],
    channels: list[str],
    regions: list[str],
    date_from: pd.Timestamp,
    date_to: pd.Timestamp,
) -> pd.DataFrame:
    filtered = df
    if item_types:
        filtered = filtered[filtered["Item Type"].isin(item_types)]
    if channels:
        filtered = filtered[filtered["Sales Channel"].isin(channels)]
    if regions:
        filtered = filtered[filtered["Region"].isin(regions)]
    if date_from is not None:
        filtered = filtered[filtered["Order Date"] >= date_from]
    if date_to is not None:
        filtered = filtered[filtered["Order Date"] <= date_to]
    return filtered


def region_aggregates(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(
            columns=["Region", "Total Revenue", "Total Profit", "Orders", "Units Sold"]
        )
    aggregated = (
        df.groupby("Region", as_index=False)
        .agg(
            **{
                "Total Revenue": ("Total Revenue", "sum"),
                "Total Profit": ("Total Profit", "sum"),
                "Orders": ("Order ID", "count"),
                "Units Sold": ("Units Sold", "sum"),
            }
        )
        .sort_values("Total Revenue", ascending=False)
        .reset_index(drop=True)
    )
    aggregated["Total Revenue"] = aggregated["Total Revenue"].round(2)
    aggregated["Total Profit"] = aggregated["Total Profit"].round(2)
    aggregated["Units Sold"] = aggregated["Units Sold"].round().astype("int64")
    return aggregated


def horizontal_bar_chart(
    data: pd.DataFrame,
    value_column: str,
    title: str,
    color: str = "#2b6cb0",
) -> alt.Chart:
    return (
        alt.Chart(data)
        .mark_bar(color=color)
        .encode(
            x=alt.X(f"{value_column}:Q", title=title),
            y=alt.Y(
                "Регион:N",
                sort=alt.EncodingSortField(field=value_column, order="ascending"),
                title="Регион",
                axis=alt.Axis(labelLimit=300),
            ),
            tooltip=[
                alt.Tooltip("Регион:N", title="Регион"),
                alt.Tooltip(f"{value_column}:Q", title=title, format=",.2f"),
            ],
        )
        .properties(height=450)
    )


def main() -> None:
    st.set_page_config(page_title="Дашборд продаж", layout="wide")
    st.title("Дашборд продаж")

    if not DB_PATH.exists():
        st.error("База sales.db не найдена. Сначала выполните: python etl.py")
        st.stop()

    df = load_sales()

    min_date = df["Order Date"].min().date()
    max_date = df["Order Date"].max().date()

    st.sidebar.header("Фильтры")

    date_from = st.sidebar.date_input(
        "Дата заказа с",
        value=min_date,
        min_value=min_date,
        max_value=max_date,
    )
    date_to = st.sidebar.date_input(
        "Дата заказа по",
        value=max_date,
        min_value=min_date,
        max_value=max_date,
    )

    if date_from > date_to:
        st.sidebar.error("Дата 'с' не может быть позже даты 'по'")
        st.stop()

    item_types = st.sidebar.multiselect(
        "Тип товара",
        options=sorted(df["Item Type"].dropna().unique()),
        placeholder="Выберите тип товара",
    )
    channels = st.sidebar.multiselect(
        "Канал продаж",
        options=sorted(df["Sales Channel"].dropna().unique()),
        placeholder="Выберите канал продаж",
    )
    regions = st.sidebar.multiselect(
        "Регион",
        options=sorted(df["Region"].dropna().unique()),
        placeholder="Выберите регион",
    )

    filtered = apply_filters(
        df,
        item_types,
        channels,
        regions,
        pd.Timestamp(date_from),
        pd.Timestamp(date_to) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1),
    )

    totals_revenue = float(filtered["Total Revenue"].sum())
    totals_profit = float(filtered["Total Profit"].sum())

    revenue_col, profit_col, orders_col = st.columns(3)
    revenue_col.metric("Общая выручка", f"{totals_revenue:,.2f}")
    profit_col.metric("Общая прибыль", f"{totals_profit:,.2f}")
    orders_col.metric("Заказов", f"{len(filtered):,}")

    aggregates = region_aggregates(filtered)

    if not aggregates.empty:
        leader = aggregates.iloc[0]
        st.metric(
            "Лидер по выручке",
            f"{leader['Region']} — {leader['Total Revenue']:,.2f}",
        )

    st.subheader("Агрегаты по регионам")

    if aggregates.empty:
        st.info("Нет данных для отображения.")
        return

    display_df = aggregates.rename(
        columns={
            "Region": "Регион",
            "Total Revenue": "Выручка",
            "Total Profit": "Прибыль",
            "Orders": "Заказов",
            "Units Sold": "Продано, шт",
        }
    )

    leader_region = aggregates.iloc[0]["Region"]

    def highlight_leader(row: pd.Series) -> list[str]:
        if row["Регион"] == leader_region:
            return ["background-color: #d4f8d4"] * len(row)
        return [""] * len(row)

    st.dataframe(
        display_df.style.apply(highlight_leader, axis=1),
        column_config={
            "Выручка": st.column_config.NumberColumn(format="%.2f"),
            "Прибыль": st.column_config.NumberColumn(format="%.2f"),
            "Заказов": st.column_config.NumberColumn(format="%d"),
            "Продано, шт": st.column_config.NumberColumn(format="%.0f"),
        },
        hide_index=True,
        width="stretch",
    )

    chart_col, profit_chart_col = st.columns(2)

    with chart_col:
        st.subheader("Выручка по регионам")
        st.altair_chart(
            horizontal_bar_chart(display_df, "Выручка", "Выручка"),
            width="stretch",
        )

    with profit_chart_col:
        st.subheader("Прибыль по регионам")
        st.altair_chart(
            horizontal_bar_chart(display_df, "Прибыль", "Прибыль", color="#38a169"),
            width="stretch",
        )


if __name__ == "__main__":
    main()