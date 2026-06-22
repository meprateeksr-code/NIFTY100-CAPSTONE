from src.etl.normaliser import normalize_ticker, normalize_year


def test_normalize_ticker():
    assert normalize_ticker("tcs") == "TCS"


def test_normalize_ticker_spaces():
    assert normalize_ticker(" infy ") == "INFY"


def test_normalize_year_int():
    assert normalize_year(2024) == 2024


def test_normalize_year_string():
    assert normalize_year("2024") == 2024


def test_normalize_year_financial():
    assert normalize_year("2023-24") == 2023