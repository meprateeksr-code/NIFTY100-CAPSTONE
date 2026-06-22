import os
import pandas as pd

RAW_PATH = "data/raw"

excel_files = [
    "companies.xlsx",
    "profitandloss.xlsx",
    "balancesheet.xlsx",
    "cashflow.xlsx",
    "analysis.xlsx",
    "documents.xlsx",
    "prosandcons.xlsx",
    "sectors.xlsx",
    "stock_prices.xlsx",
    "financial_ratios.xlsx",
    "peer_groups.xlsx",
    "market_cap.xlsx"
]

print("\n" + "=" * 100)
print("CHECKING ALL EXCEL FILES")
print("=" * 100)

for file in excel_files:

    file_path = os.path.join(RAW_PATH, file)

    print("\n" + "-" * 100)
    print(f"FILE: {file}")

    if not os.path.exists(file_path):
        print("❌ File Not Found")
        continue

    try:
        # Bluestock files: header is on row 2 (index=1)
        df = pd.read_excel(file_path, header=1)

        print(f"✅ Rows    : {len(df)}")
        print(f"✅ Columns : {len(df.columns)}")

        print("\nColumn Names:")
        for i, col in enumerate(df.columns, start=1):
            print(f"{i:02d}. {col}")

        print("\nSample Record:")
        print(df.head(1).to_dict("records")[0])

    except Exception as e:
        print(f"❌ ERROR: {e}")

print("\n" + "=" * 100)
print("CHECK COMPLETE")
print("=" * 100)