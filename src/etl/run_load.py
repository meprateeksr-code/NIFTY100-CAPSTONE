import os
import pandas as pd
import traceback

from src.etl.loader import load_excel, get_connection


RAW_PATH = "data/raw"

FILES = {
    "companies": "companies.xlsx",
    "sectors": "sectors.xlsx",
    "profitandloss": "profitandloss.xlsx",
    "balancesheet": "balancesheet.xlsx",
    "cashflow": "cashflow.xlsx",
    "analysis": "analysis.xlsx",
    "documents": "documents.xlsx",
    "prosandcons": "prosandcons.xlsx",
    "financial_ratios": "financial_ratios.xlsx",
    "stock_prices": "stock_prices.xlsx",
    "peer_groups": "peer_groups.xlsx",
    "market_cap": "market_cap.xlsx"
}


def main():

    conn = get_connection()

    audit = []

    for table, file in FILES.items():

        try:
            path = os.path.join(RAW_PATH, file)

            print(f"\nLoading {table} ...")

            df = load_excel(path)

            print(f"Rows Found: {len(df)}")
            print(f"Columns: {list(df.columns)}")

            df.to_sql(
                name=table,
                con=conn,
                if_exists="append",
                index=False
            )

            print(f"[OK] {table}: {len(df)} rows loaded")

            audit.append({
                "table": table,
                "rows_loaded": len(df),
                "status": "SUCCESS"
            })

        except Exception as e:

            print("\n" + "=" * 80)
            print(f"TABLE FAILED: {table}")
            print(f"ERROR TYPE: {type(e).__name__}")
            print(f"ERROR MESSAGE: {e}")
            traceback.print_exc()
            print("=" * 80)

            audit.append({
                "table": table,
                "rows_loaded": 0,
                "status": f"FAILED - {e}"
            })

    os.makedirs("output", exist_ok=True)

    pd.DataFrame(audit).to_csv(
        "output/load_audit.csv",
        index=False
    )

    conn.close()

    print("\nLoad Complete")
    print("Audit File Saved: output/load_audit.csv")


if __name__ == "__main__":
    main()