import os
import pandas as pd
import sqlite3

from src.etl.loader import load_excel, get_connection

LOAD_ORDER = [
    ("companies", "companies.xlsx"),
    ("sectors", "sectors.xlsx"),

    ("profitandloss", "profitandloss.xlsx"),
    ("balancesheet", "balancesheet.xlsx"),
    ("cashflow", "cashflow.xlsx"),

    ("analysis", "analysis.xlsx"),
    ("documents", "documents.xlsx"),
    ("prosandcons", "prosandcons.xlsx"),

    ("financial_ratios", "financial_ratios.xlsx"),
    ("stock_prices", "stock_prices.xlsx"),
    ("peer_groups", "peer_groups.xlsx"),
    ("market_cap", "market_cap.xlsx")
]


RAW_PATH = "data/raw"
OUTPUT_PATH = "output"


def load_table(conn, table_name, file_name):

    file_path = os.path.join(RAW_PATH, file_name)

    df = load_excel(file_path)

    df.to_sql(
        table_name,
        conn,
        if_exists="append",
        index=False
    )

    return len(df)


def main():

    conn = get_connection()

    audit = []

    try:

        for table_name, file_name in LOAD_ORDER:

            try:

                rows = load_table(
                    conn,
                    table_name,
                    file_name
                )

                print(f"[OK] {table_name}: {rows}")

                audit.append({
                    "table_name": table_name,
                    "rows_loaded": rows,
                    "status": "SUCCESS"
                })

            except Exception as e:

                print(f"[FAILED] {table_name}: {e}")

                audit.append({
                    "table_name": table_name,
                    "rows_loaded": 0,
                    "status": str(e)
                })

        os.makedirs(OUTPUT_PATH, exist_ok=True)

        pd.DataFrame(audit).to_csv(
            f"{OUTPUT_PATH}/load_audit.csv",
            index=False
        )

        print("\nLoad Complete")

    finally:
        conn.close()


if __name__ == "__main__":
    main()