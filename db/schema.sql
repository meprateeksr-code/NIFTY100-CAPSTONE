-- =====================================================
-- 1. COMPANIES (MASTER TABLE)
-- =====================================================
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    company_logo TEXT,
    company_name VARCHAR(255) NOT NULL UNIQUE,
    chart_link TEXT,
    about_company TEXT,
    website TEXT,
    nse_profile TEXT,
    bse_profile TEXT,
    face_value DECIMAL(10,2),
    book_value DECIMAL(10,2),
    roce_percentage DECIMAL(10,2),
    roe_percentage DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_companies_name ON companies(company_name);

-- =====================================================
-- 2. SECTORS
-- =====================================================
CREATE TABLE sectors (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    broad_sector VARCHAR(255),
    sub_sector VARCHAR(255),
    index_weight_pct DECIMAL(10,2),
    market_cap_category VARCHAR(100)
);

CREATE INDEX idx_sectors_company ON sectors(company_id);

-- =====================================================
-- 3. PROFIT AND LOSS
-- =====================================================
CREATE TABLE profitandloss (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    year INT,

    sales DECIMAL(20,2) DEFAULT 0,
    expenses DECIMAL(20,2) DEFAULT 0,
    operating_profit DECIMAL(20,2) DEFAULT 0,
    opm_percentage DECIMAL(10,2),

    other_income DECIMAL(20,2) DEFAULT 0,
    interest DECIMAL(20,2) DEFAULT 0,
    depreciation DECIMAL(20,2) DEFAULT 0,

    profit_before_tax DECIMAL(20,2),
    tax_percentage DECIMAL(10,2),
    net_profit DECIMAL(20,2),
    eps DECIMAL(10,2),
    dividend_payout DECIMAL(10,2),

    UNIQUE(company_id, year)
);

CREATE INDEX idx_pl_company ON profitandloss(company_id);

-- =====================================================
-- 4. BALANCE SHEET
-- =====================================================
CREATE TABLE balancesheet (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    year INT,

    equity_capital DECIMAL(20,2),
    reserves DECIMAL(20,2),
    borrowings DECIMAL(20,2),
    other_liabilities DECIMAL(20,2),
    total_liabilities DECIMAL(20,2),

    fixed_assets DECIMAL(20,2),
    cwip DECIMAL(20,2),
    investments DECIMAL(20,2),
    other_asset DECIMAL(20,2),
    total_assets DECIMAL(20,2),

    UNIQUE(company_id, year)
);

CREATE INDEX idx_bs_company ON balancesheet(company_id);

-- =====================================================
-- 5. CASH FLOW
-- =====================================================
CREATE TABLE cashflow (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    year INT,

    operating_activity DECIMAL(20,2),
    investing_activity DECIMAL(20,2),
    financing_activity DECIMAL(20,2),
    net_cash_flow DECIMAL(20,2),

    UNIQUE(company_id, year)
);

CREATE INDEX idx_cf_company ON cashflow(company_id);

-- =====================================================
-- 6. FINANCIAL RATIOS
-- =====================================================
CREATE TABLE financial_ratios (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    year INT,

    net_profit_margin_pct DECIMAL(10,2),
    operating_profit_margin_pct DECIMAL(10,2),
    return_on_equity_pct DECIMAL(10,2),
    debt_to_equity DECIMAL(10,2),
    interest_coverage DECIMAL(10,2),
    asset_turnover DECIMAL(10,2),

    free_cash_flow_cr DECIMAL(20,2),
    capex_cr DECIMAL(20,2),

    earnings_per_share DECIMAL(10,2),
    book_value_per_share DECIMAL(10,2),
    dividend_payout_ratio_pct DECIMAL(10,2),

    total_debt_cr DECIMAL(20,2),
    cash_from_operations_cr DECIMAL(20,2),

    UNIQUE(company_id, year)
);

CREATE INDEX idx_ratios_company ON financial_ratios(company_id);

-- =====================================================
-- 7. STOCK PRICES
-- =====================================================
CREATE TABLE stock_prices (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    date DATE,

    open_price DECIMAL(10,2),
    high_price DECIMAL(10,2),
    low_price DECIMAL(10,2),
    close_price DECIMAL(10,2),
    volume BIGINT,
    adjusted_close DECIMAL(10,2),

    UNIQUE(company_id, date)
);

CREATE INDEX idx_stock_company_date ON stock_prices(company_id, date);
CREATE INDEX idx_stock_date ON stock_prices(date);

-- =====================================================
-- 8. MARKET CAP
-- =====================================================
CREATE TABLE market_cap (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    year INT,

    market_cap_crore DECIMAL(20,2),
    enterprise_value_crore DECIMAL(20,2),
    pe_ratio DECIMAL(10,2),
    pb_ratio DECIMAL(10,2),
    ev_ebitda DECIMAL(10,2),
    dividend_yield_pct DECIMAL(10,2),

    UNIQUE(company_id, year)
);

CREATE INDEX idx_marketcap_company ON market_cap(company_id);

-- =====================================================
-- 9. ANALYSIS
-- =====================================================
CREATE TABLE analysis (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    year INT,

    compounded_sales_growth DECIMAL(10,2),
    compounded_profit_growth DECIMAL(10,2),
    stock_price_cagr DECIMAL(10,2),
    roe DECIMAL(10,2),

    UNIQUE(company_id, year)
);

-- =====================================================
-- 10. DOCUMENTS
-- =====================================================
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    year INT,
    annual_report TEXT,

    UNIQUE(company_id, year)
);

-- =====================================================
-- 11. PROS AND CONS
-- =====================================================
CREATE TABLE prosandcons (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    pros TEXT,
    cons TEXT
);

CREATE INDEX idx_proscons_company ON prosandcons(company_id);

-- =====================================================
-- 12. PEER GROUPS (FIXED MODEL)
-- =====================================================
CREATE TABLE peer_groups (
    id SERIAL PRIMARY KEY,
    peer_group_name VARCHAR(255) NOT NULL UNIQUE
);

CREATE TABLE company_peer_mapping (
    id SERIAL PRIMARY KEY,
    company_id INT REFERENCES companies(id) ON DELETE CASCADE,
    peer_group_id INT REFERENCES peer_groups(id) ON DELETE CASCADE,
    is_benchmark BOOLEAN DEFAULT FALSE,

    UNIQUE(company_id, peer_group_id)
);

CREATE INDEX idx_peer_company ON company_peer_mapping(company_id);