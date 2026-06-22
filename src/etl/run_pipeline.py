import os
import pandas as pd

from loader import load_excel, load_df_to_sql

RAW_PATH = "data/raw"


def run_pipeline():

    audit = []

    files_map = {
        "companies": "companies.xlsx",
        "profitandloss": "profitandloss.xlsx",
        "balancesheet": "balancesheet.xlsx",
        "cashflow": "cashflow.xlsx",
        "stock_prices": "stock_prices.xlsx",
        "sectors": "sectors.xlsx",
        "financial_ratios": "financial_ratios.xlsx",
        "analysis": "analysis.xlsx",
        "documents": "documents.xlsx",
        "prosandcons": "prosandcons.xlsx"
    }

    for table, file in files_map.items():
        file_path = os.path.join(RAW_PATH, file)

        try:
            df = load_excel(file_path)

            rows = len(df)

            load_df_to_sql(df, table)

            audit.append({
                "table": table,
                "loaded": rows,
                "status": "SUCCESS"
            })

        except Exception as e:
            audit.append({
                "table": table,
                "loaded": 0,
                "status": f"FAILED: {str(e)}"
            })

    audit_df = pd.DataFrame(audit)
    os.makedirs("output", exist_ok=True)
    audit_df.to_csv("output/load_audit.csv", index=False)

    print("Pipeline Completed")


# IMPORTANT: call function
if __name__ == "__main__":
    run_pipeline()