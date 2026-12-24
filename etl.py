"""Load sales CSV into SQLite and print summary rankings."""

import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "sales.db"
TABLE_NAME = "sales"

DATE_COLUMNS = ["Order Date", "Ship Date"]
NUMERIC_COLUMNS = [
    "Units Sold",
    "Unit Price",
    "Unit Cost",
    "Total Revenue",
    "Total Cost",
    "Total Profit",
]


def resolve_csv_path() -> Path:
    """Prefer data.csv, then the file shipped with this project."""
    for name in ("data.csv", "amazon_sales_data.csv"):
        path = BASE_DIR / name
        if path.exists():
            return path
    raise FileNotFoundError(
        "Не найден data.csv или amazon_sales_data.csv в папке проекта."
    )


def load_and_clean(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df.columns = df.columns.str.strip()

    for column in df.columns:
        if df[column].dtype == object:
            df[column] = df[column].apply(
                lambda value: value.strip() if isinstance(value, str) else value
            )
            df[column] = df[column].replace("", pd.NA)

    df = df.dropna(how="all").reset_index(drop=True)

    for column in DATE_COLUMNS:
        df[column] = pd.to_datetime(df[column], format="%m/%d/%Y", errors="coerce")

    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df["Units Sold"] = df["Units Sold"].round().astype("Int64")
    return df


def save_to_sqlite(df: pd.DataFrame, db_path: Path) -> None:
    with sqlite3.connect(db_path) as connection:
        df.to_sql(TABLE_NAME, connection, if_exists="replace", index=False)


def _print_top(frame: pd.DataFrame, label: str, value: str, title: str) -> None:
    print(title)
    top = (
        frame.groupby(label, as_index=False)[value]
        .sum()
        .sort_values(value, ascending=False)
        .head(5)
    )
    for rank, row in enumerate(top.itertuples(index=False), start=1):
        name = row[0]
        amount = row[1]
        print(f"  {rank}. {name}: {amount:,.2f}")
    print()


def print_summary(df: pd.DataFrame) -> None:
    _print_top(df, "Region", "Total Revenue", "Топ-5 регионов по Total Revenue:")
    _print_top(df, "Region", "Total Profit", "Топ-5 регионов по Total Profit:")
    _print_top(df, "Item Type", "Total Revenue", "Топ-5 типов товаров по Total Revenue:")
    print(f"Всего строк: {len(df)}")
    print(f"Уникальных стран: {df['Country'].nunique(dropna=True)}")
    print(f"Уникальных товаров: {df['Item Type'].nunique(dropna=True)}")


def main() -> None:
    csv_path = resolve_csv_path()
    df = load_and_clean(csv_path)
    save_to_sqlite(df, DB_PATH)
    print(f"Загружено {len(df)} строк из {csv_path.name} в {DB_PATH.name}, таблица {TABLE_NAME}.")
    print()
    print_summary(df)


if __name__ == "__main__":
    main()
