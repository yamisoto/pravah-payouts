# pravah-payouts

Fees, T+1 settlement and merchant payouts for **Pravah Payments**.

> Pravah Payments and every merchant, person and key in this repository are fictional.
> This is a small demo app that the Shipyard bot works on.

## What is in here

| Path | What it does |
|---|---|
| `src/payouts/fees.py` | MDR and GST on MDR per payment method, half-up rounding in integer paise |
| `src/payouts/settlement.py` | T+1 settlement dates, per-merchant payout batches, splitting payouts into bank tranches |
| `src/payouts/merchants.py` | Merchant records, IFSC checks, merchants by city |
| `src/payouts/retry.py` | Retries for partner-bank calls with exponential backoff and jitter |
| `src/payouts/db.py` | SQLite storage; applies `migrations/*.sql` |
| `src/payouts/api.py` | Internal HTTP API (`/health`, `/fees/quote`) |
| `src/auth/` | Merchant API keys (**protected path**) |
| `migrations/` | Database schema (**protected path**) |

## Development

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q
ruff check .
```

## Shipyard

Pull requests are triaged and reviewed by Shipyard. Its rules are in `.shipyard/policy.yaml`
(always read from `main`) and the labels it may use are in `.shipyard/labels.yml`.
Changes under `.github/workflows/`, `.shipyard/`, `src/auth/` and `migrations/` are never
merged by the bot; a human merges them.
