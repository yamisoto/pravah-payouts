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

## Re-sending a payout file

Only re-send when the partner bank confirms it did not process the first file.

1. Get the bank's written confirmation (email or ticket) and link it in the incident.
2. Check the batch status is still `sent`, not `settled`, for every line.
3. Re-send with the **same** idempotency key as the first upload, so the bank drops duplicates.
4. Watch the acknowledgement folder; the bank should answer within 15 minutes.
5. If no acknowledgement arrives, call the bank's payout desk before trying again.

Never edit amounts in a file you are re-sending. If an amount is wrong, cancel the batch and build a new one.

## Partner-bank errors

Timeouts, HTTP 503 and rate limits are retried with exponential backoff (`call_with_retry`).
Any other error stops the run; do not retry it by hand without the on-call lead.
