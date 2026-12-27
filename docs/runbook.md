# Payouts runbook

## Daily payout run

1. At 06:00 IST the payout job builds one batch per settlement date with `build_payout_batch`.
2. Each merchant's net amount is split into tranches no larger than the rail's per-transfer cap.
3. The batch is written to the partner bank's SFTP folder and its status set to `sent`.

## When a merchant reports a missing payout

1. Look up the merchant's payouts: `payouts_for_merchant(conn, merchant_id)`.
2. Check the settlement date. Weekends and bank holidays move it to the next business day.
3. Check that the merchant is payable (valid IFSC and account number).
4. If the payout is `failed`, open an incident in the payouts channel before retrying.

## Partner-bank errors

Timeouts, HTTP 503 and rate limits are retried with exponential backoff (`call_with_retry`).
Any other error stops the run; do not retry it by hand without the on-call lead.
