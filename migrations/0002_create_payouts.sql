-- One row per scheduled payout. Amounts are integer paise.
CREATE TABLE payouts (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    merchant_id  TEXT    NOT NULL REFERENCES merchants (id),
    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
    settle_on    TEXT    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'sent', 'settled', 'failed'))
);

CREATE INDEX idx_payouts_merchant ON payouts (merchant_id);
