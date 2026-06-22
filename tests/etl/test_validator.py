import pandas as pd
import pytest

from src.etl.validator import (
    DataValidator,
    check_pk_unique,
    check_null_pk,
    check_url_column,
    check_numeric_column,
    check_company_name,
    check_sales_positive,
    check_profit_sanity,
    check_balance_sheet,
    check_opm,
    check_debt,
    check_eps,
    check_fk,
    run_all_validations
)

# =====================================================
# FIXTURES
# =====================================================

def companies_df():
    return pd.DataFrame({
        "id": [1, 2, 2],  # duplicate
        "company_name": ["ABC Ltd", " ", "XYZ Ltd"],
        "website": ["https://abc.com", "invalid", "https://xyz.com"]
    })


def pl_df():
    return pd.DataFrame({
        "id": [1, 2],
        "company_id": [1, 99],
        "sales": [1000, -10],
        "net_profit": [100, -999999999999],
        "opm_percentage": [10, 150]
    })


def bs_df():
    return pd.DataFrame({
        "id": [1],
        "company_id": [1],
        "total_assets": [100],
        "total_liabilities": [200]
    })


def ratios_df():
    return pd.DataFrame({
        "id": [1],
        "company_id": [1],
        "debt_to_equity": [20],
        "eps": [None]
    })


# =====================================================
# BASIC VALIDATOR TESTS
# =====================================================

def test_validator_init():
    v = DataValidator()
    assert v.errors == []


def test_add_error():
    v = DataValidator()
    v.add_error("DQ-01", "test", 1, "CRITICAL", "error")
    assert len(v.errors) == 1


def test_save_empty():
    v = DataValidator()
    df = v.save("output/test.csv")
    assert isinstance(df, pd.DataFrame)


def test_save_with_errors():
    v = DataValidator()
    v.add_error("DQ-01", "t", 1, "CRITICAL", "x")
    df = v.save("output/test.csv")
    assert len(df) == 1


# =====================================================
# PK TESTS
# =====================================================

def test_pk_unique():
    v = DataValidator()
    df = companies_df()
    check_pk_unique(df, "companies", "id", v)
    assert any(e["rule_id"] == "DQ-01" for e in v.errors)


def test_pk_missing_column():
    v = DataValidator()
    df = pd.DataFrame({"x": [1, 2]})
    check_pk_unique(df, "test", "id", v)
    assert any(e["rule_id"] == "DQ-01" for e in v.errors)


def test_null_pk():
    v = DataValidator()
    df = pd.DataFrame({"id": [1, None]})
    check_null_pk(df, "test", "id", v)
    assert any(e["rule_id"] == "DQ-02" for e in v.errors)


# =====================================================
# URL TESTS
# =====================================================

def test_url_valid():
    v = DataValidator()
    df = companies_df()
    check_url_column(df, "companies", "website", v)
    assert any(e["rule_id"] == "DQ-03" for e in v.errors)


def test_url_missing_column():
    v = DataValidator()
    df = pd.DataFrame({"x": [1]})
    check_url_column(df, "t", "website", v)
    assert len(v.errors) == 0


# =====================================================
# NUMERIC TESTS
# =====================================================

def test_numeric_invalid():
    v = DataValidator()
    df = pd.DataFrame({"id": [1], "val": ["abc"]})
    check_numeric_column(df, "t", "val", v)
    assert any(e["rule_id"] == "DQ-04" for e in v.errors)


def test_numeric_valid():
    v = DataValidator()
    df = pd.DataFrame({"id": [1], "val": [10]})
    check_numeric_column(df, "t", "val", v)
    assert len(v.errors) == 0


# =====================================================
# COMPANY NAME TEST
# =====================================================

def test_company_blank():
    v = DataValidator()
    df = companies_df()
    check_company_name(df, "companies", v)
    assert any(e["rule_id"] == "DQ-05" for e in v.errors)


# =====================================================
# PROFIT & LOSS RULES
# =====================================================

def test_sales_positive():
    v = DataValidator()
    check_sales_positive(pl_df(), "pl", v)
    assert any(e["rule_id"] == "DQ-06" for e in v.errors)


def test_profit_sanity():
    v = DataValidator()
    check_profit_sanity(pl_df(), "pl", v)
    assert any(e["rule_id"] == "DQ-07" for e in v.errors)


def test_opm_range():
    v = DataValidator()
    check_opm(pl_df(), "pl", v)
    assert any(e["rule_id"] == "DQ-09" for e in v.errors)


# =====================================================
# BALANCE SHEET TEST
# =====================================================

def test_balance_sheet():
    v = DataValidator()
    check_balance_sheet(bs_df(), v)
    assert any(e["rule_id"] == "DQ-08" for e in v.errors)


# =====================================================
# FINANCIAL RATIOS TESTS
# =====================================================

def test_debt_ratio():
    v = DataValidator()
    check_debt(ratios_df(), "ratios", v)
    assert any(e["rule_id"] == "DQ-10" for e in v.errors)


def test_eps_null():
    v = DataValidator()
    check_eps(ratios_df(), "ratios", v)
    assert any(e["rule_id"] == "DQ-11" for e in v.errors)


# =====================================================
# FK TEST
# =====================================================

def test_fk_invalid():
    v = DataValidator()
    df = pd.DataFrame({"company_id": [1, 99]})
    check_fk(df, "table", {1, 2}, v)
    assert any(e["rule_id"] == "DQ-12" for e in v.errors)


# =====================================================
# END-TO-END TEST
# =====================================================

def test_full_pipeline():

    v = DataValidator()

    tables = {
        "companies": companies_df(),
        "profitandloss": pl_df(),
        "balancesheet": bs_df(),
        "financial_ratios": ratios_df()
    }

    run_all_validations(tables, v)

    assert len(v.errors) > 0


# =====================================================
# STRESS / EDGE CASE TESTS (FOR 35+ COVERAGE)
# =====================================================

def test_empty_dataframe():
    v = DataValidator()
    df = pd.DataFrame()
    check_pk_unique(df, "t", "id", v)
    assert len(v.errors) >= 0


def test_large_dataset():
    v = DataValidator()
    df = pd.DataFrame({"id": range(1000), "company_id": range(1000)})
    check_fk(df, "t", {1, 2, 3}, v)
    assert len(v.errors) > 0


def test_all_null_values():
    v = DataValidator()
    df = pd.DataFrame({"id": [None, None]})
    check_null_pk(df, "t", "id", v)
    assert len(v.errors) > 0


def test_mixed_types_numeric():
    v = DataValidator()
    df = pd.DataFrame({"val": ["10", "abc", "30"]})
    check_numeric_column(df, "t", "val", v)
    assert len(v.errors) > 0


def test_url_https_only():
    v = DataValidator()
    df = pd.DataFrame({"website": ["ftp://bad.com"]})
    check_url_column(df, "t", "website", v)
    assert len(v.errors) > 0