import os
import pandas as pd


# =====================================================
# CORE VALIDATOR CLASS
# =====================================================

class DataValidator:

    def __init__(self):
        self.errors = []

    def add_error(self, rule_id, table_name, record_id, severity, message):
        self.errors.append({
            "rule_id": rule_id,
            "table_name": table_name,
            "record_id": record_id,
            "severity": severity,
            "message": message
        })

    def save(self, path="output/validation_failures.csv"):
        os.makedirs("output", exist_ok=True)

        df = pd.DataFrame(self.errors) if self.errors else pd.DataFrame(
            columns=["rule_id", "table_name", "record_id", "severity", "message"]
        )

        df.to_csv(path, index=False)
        return df


# =====================================================
# DQ-01 PRIMARY KEY UNIQUE
# =====================================================

def check_pk_unique(df, table_name, pk, validator):

    if pk not in df.columns:
        validator.add_error("DQ-01", table_name, None, "CRITICAL",
                            f"Missing primary key column {pk}")
        return

    dup = df[df.duplicated(subset=[pk], keep=False)]

    for _, row in dup.iterrows():
        validator.add_error("DQ-01", table_name, row[pk], "CRITICAL",
                            "Duplicate primary key")


# =====================================================
# DQ-02 NULL PRIMARY KEY
# =====================================================

def check_null_pk(df, table_name, pk, validator):

    if pk not in df.columns:
        return

    nulls = df[df[pk].isna()]

    for _, row in nulls.iterrows():
        validator.add_error("DQ-02", table_name, None, "CRITICAL",
                            "NULL primary key")


# =====================================================
# DQ-03 URL VALIDATION
# =====================================================

def check_url_column(df, table_name, col, validator):

    if col not in df.columns:
        return

    invalid = df[~df[col].astype(str).str.startswith(("http://", "https://"))]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-03", table_name, row.get("id"), "WARNING",
                            f"Invalid URL in {col}")


# =====================================================
# DQ-04 NUMERIC VALIDATION
# =====================================================

def check_numeric_column(df, table_name, col, validator):

    if col not in df.columns:
        return

    converted = pd.to_numeric(df[col], errors="coerce")
    invalid = df[converted.isna()]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-04", table_name, row.get("id"), "WARNING",
                            f"Invalid numeric in {col}")


# =====================================================
# DQ-05 COMPANY NAME VALIDATION
# =====================================================

def check_company_name(df, table_name, validator):

    if "company_name" not in df.columns:
        return

    invalid = df[df["company_name"].astype(str).str.strip() == ""]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-05", table_name, row.get("id"), "CRITICAL",
                            "Empty company name")


# =====================================================
# DQ-06 SALES POSITIVE
# =====================================================

def check_sales_positive(df, table_name, validator):

    if "sales" not in df.columns:
        return

    invalid = df[df["sales"] <= 0]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-06", table_name, row.get("id"), "CRITICAL",
                            "Sales must be positive")


# =====================================================
# DQ-07 PROFIT SANITY
# =====================================================

def check_profit_sanity(df, table_name, validator):

    if "net_profit" not in df.columns:
        return

    invalid = df[df["net_profit"] < -1e12]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-07", table_name, row.get("id"), "WARNING",
                            "Extreme negative profit")


# =====================================================
# DQ-08 BALANCE SHEET CHECK
# =====================================================

def check_balance_sheet(df, validator):

    if not {"total_assets", "total_liabilities"}.issubset(df.columns):
        return

    diff = abs(df["total_assets"] - df["total_liabilities"])
    invalid = df[diff > 1]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-08", "balancesheet", row.get("id"), "CRITICAL",
                            "Balance sheet mismatch")


# =====================================================
# DQ-09 OPM CHECK
# =====================================================

def check_opm(df, table_name, validator):

    if "opm_percentage" not in df.columns:
        return

    invalid = df[(df["opm_percentage"] < 0) | (df["opm_percentage"] > 100)]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-09", table_name, row.get("id"), "WARNING",
                            "OPM out of range")


# =====================================================
# DQ-10 DEBT CHECK
# =====================================================

def check_debt(df, table_name, validator):

    if "debt_to_equity" not in df.columns:
        return

    invalid = df[df["debt_to_equity"] > 10]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-10", table_name, row.get("id"), "WARNING",
                            "High debt-to-equity")


# =====================================================
# DQ-11 EPS CHECK
# =====================================================

def check_eps(df, table_name, validator):

    if "eps" not in df.columns:
        return

    invalid = df[df["eps"].isna()]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-11", table_name, row.get("id"), "CRITICAL",
                            "EPS missing")


# =====================================================
# DQ-12 FOREIGN KEY CHECK
# =====================================================

def check_fk(df, table_name, valid_ids, validator):

    if "company_id" not in df.columns:
        return

    invalid = df[~df["company_id"].isin(valid_ids)]

    for _, row in invalid.iterrows():
        validator.add_error("DQ-12", table_name, row.get("company_id"), "CRITICAL",
                            "Invalid foreign key")


# =====================================================
# MAIN ORCHESTRATOR
# =====================================================

def run_all_validations(tables, validator):

    valid_company_ids = set(tables["companies"]["id"])

    for name, df in tables.items():

        # -------------------------
        # PK RULES
        # -------------------------
        if "id" in df.columns:
            check_pk_unique(df, name, "id", validator)
            check_null_pk(df, name, "id", validator)

        # -------------------------
        # COMPANY TABLE RULES
        # -------------------------
        if name == "companies":
            check_url_column(df, name, "website", validator)
            check_company_name(df, name, validator)

        # -------------------------
        # FK RULES
        # -------------------------
        if "company_id" in df.columns:
            check_fk(df, name, valid_company_ids, validator)

        # -------------------------
        # FINANCIAL RULES
        # -------------------------
        if name == "profitandloss":
            check_sales_positive(df, name, validator)
            check_profit_sanity(df, name, validator)

        if name == "balancesheet":
            check_balance_sheet(df, validator)

        if name == "financial_ratios":
            check_debt(df, name, validator)
            check_eps(df, name, validator)

        if "opm_percentage" in df.columns:
            check_opm(df, name, validator)

        # -------------------------
        # GENERIC NUMERIC CHECK
        # -------------------------
        for col in df.columns:
            if col in ["id", "company_id"]:
                continue

            if df[col].dtype == "object":
                continue

            check_numeric_column(df, name, col, validator)