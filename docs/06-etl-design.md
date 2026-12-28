# 06 — ETL job design

## Job 1: `raw_to_silver`

**Inputs:** raw entity files and CDC event files for a single batch.  
**Outputs:** canonical Parquet datasets under Silver, rejected records under Quarantine, and per-entity metrics.

Responsibilities:

- Read explicit schemas; do not rely on inference for production job contracts.
- Validate required columns and data types.
- Standardise timestamps to UTC and normalise enumerated values.
- Validate CDC operation, business key and source sequence.
- Deduplicate deterministically; quarantine conflicting same-sequence events.
- Apply the event stream in source-sequence order to the current-state Silver representation, while preserving enough lineage to replay/audit.
- Emit counts for read, accepted, stale, duplicate and rejected rows.

## Job 2: `silver_to_gold`

**Inputs:** Silver current-state datasets and any required event history.  
**Outputs:** Gold business datasets and aggregates.

Responsibilities:

- Resolve late-arriving parent records according to the documented policy.
- Build customer/product/order-line/payment datasets without multiplying payment amounts.
- Build daily revenue and product/customer aggregates with explicit metric definitions.
- Run referential-integrity and reconciliation checks.
- Fail or quarantine based on rule severity; never silently discard discrepancies.

## Job 3: `gold_to_redshift`

**Inputs:** Gold Parquet for a `batch_id`.  
**Outputs:** Redshift staging, dimensions, facts, analytics objects and audit records.

Responsibilities:

1. Load batch rows into staging with `batch_id` and source lineage.
2. Validate staged counts, keys and numeric totals.
3. Apply SCD2 changes to customer dimension using effective timestamps and current-row logic.
4. Merge order-line and payment facts independently at their declared grains.
5. Reconcile source/Gold/warehouse counts and amounts.
6. Mark the batch successful only after all required merges and checks pass.

## Idempotency contract

- Same `batch_id` and same source content: rerun produces the same final warehouse state.
- Same business key with a newer source sequence: update current-state records or create a new SCD2 version as appropriate.
- Older sequence arriving late: do not overwrite a newer applied state.
- Failure before merge: staging can be safely reloaded.
- Failure during a multi-table load: retry must detect partial work and converge without duplicate facts; audit status must not falsely say success.

## Glue bookmarks

Bookmarks may be enabled only for sources and read patterns where their semantics are understood. They are not used as the sole source of truth for CDC ordering, exactly-once processing, warehouse commit state or batch replay. The batch manifest and Redshift audit ledger own those concerns.
