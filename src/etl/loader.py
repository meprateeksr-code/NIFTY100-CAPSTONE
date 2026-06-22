import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = "db/nifty100.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def load_excel(file_path):

    file_name = Path(file_path).name.lower()

    header1_files = [
        "companies.xlsx",
        "profitandloss.xlsx",
        "balancesheet.xlsx",
        "cashflow.xlsx",
        "analysis.xlsx",
        "documents.xlsx",
        "prosandcons.xlsx"
    ]

    header0_files = [
        "sectors.xlsx",
        "stock_prices.xlsx",
        "financial_ratios.xlsx",
        "peer_groups.xlsx",
        "market_cap.xlsx"
    ]

    if file_name in header1_files:
        df = pd.read_excel(file_path, header=1)

    elif file_name in header0_files:
        df = pd.read_excel(file_path, header=0)
        df = df.iloc[1:].reset_index(drop=True)

    else:
        raise ValueError(f"Unknown file format: {file_name}")

    # standardize column names
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return df


def load_df_to_sql(df, table_name):

    conn = get_connection()

    try:
        df.to_sql(
            table_name,
            conn,
            if_exists="append",
            index=False
        )

        print(f"[OK] Loaded {table_name}: {len(df)} rows")

    finally:
        conn.close()