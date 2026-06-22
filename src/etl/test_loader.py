from loader import load_excel

files = [
    "data/raw/companies.xlsx",
    "data/raw/profitandloss.xlsx",
    "data/raw/balancesheet.xlsx",
    "data/raw/cashflow.xlsx",
    "data/raw/analysis.xlsx",
    "data/raw/documents.xlsx",
    "data/raw/prosandcons.xlsx",
    "data/raw/sectors.xlsx",
    "data/raw/stock_prices.xlsx",
    "data/raw/financial_ratios.xlsx",
    "data/raw/peer_groups.xlsx",
    "data/raw/market_cap.xlsx"
]

for file in files:

    df = load_excel(file)

    print("\n" + "=" * 60)
    print(file)

    print("Rows:", len(df))
    print("Columns:", list(df.columns))