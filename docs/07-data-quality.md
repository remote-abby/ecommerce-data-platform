# 07 — Data quality and reconciliation

## Severity model

- **Reject row:** malformed or invalid record can be isolated safely.
- **Fail batch:** key collisions with conflicting payloads, missing required source delivery, schema-breaking change, or material reconciliation failure.
- **Warn:** duplicate identical events, stale CDC event, or non-critical optional-field issue.

## Required metrics

For each batch and entity, record:

- `records_read`
- `records_accepted`
- `records_rejected`
- `records_duplicate`
- `records_stale`
- `records_written`
- `source_min_sequence` / `source_max_sequence`
- `started_at`, `completed_at`, `status`

## Reconciliation examples

- Raw accepted + rejected + explicitly ignored records equals raw records read.
- Silver current-state business keys are unique.
- Every fact row resolves to required dimension keys or an explicitly approved unknown member.
- `fact_order_items` merchandise amount equals the sum of line amounts for the same filter scope.
- `fact_payments` payment amount is reconciled independently from merchandise sales.
- Batch staging counts equal the expected Gold input counts, accounting for documented filtering.
- Warehouse fact counts and aggregate totals match the staged batch's expected merge impact.

## Test scenarios

- Null and duplicate business keys.
- Identical duplicate event and conflicting duplicate event.
- Out-of-order CDC events.
- Late-arriving order/product/customer parent.
- Multiple payments for one order.
- Multiple order items for one order.
- Invalid quantity, amount and status.
- Re-run the same batch ID.
- Fail after staging but before merge; retry.
- Fail after one target table merges; retry and verify convergence.
- Schema adds an optional field; schema removes/renames a required field.
