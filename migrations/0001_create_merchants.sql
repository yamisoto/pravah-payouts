-- Merchants who receive T+1 payouts.
CREATE TABLE merchants (
    id             TEXT PRIMARY KEY,
    name           TEXT NOT NULL,
    city           TEXT NOT NULL,
    ifsc           TEXT NOT NULL,
    account_number TEXT NOT NULL,
    gstin          TEXT
);

CREATE INDEX idx_merchants_city ON merchants (city);
