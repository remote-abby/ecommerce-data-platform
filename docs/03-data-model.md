# 03 — Data contract and dimensional model

## Source entities

| Entity | Business key | Important fields | Notes |
|---|---|---|---|
| customers | `customer_id` | first_name, last_name, email, country, signup_date | Customer attributes may change over time. |
| products | `product_id` | product_name, category, price | Price on product master is not necessarily historical selling price. |
| orders | `order_id` | customer_id, order_date, status, total_amount | One order may contain many lines and payment transactions. |
| order_items | `order_item_id` | order_id, product_id, quantity, unit_price | `unit_price` is the transaction-time selling price. |
| payments | `payment_id` | order_id, payment_date, payment_method, amount, payment_status | Multiple payment records may exist per order. |

All source records also carry CDC metadata in the synthetic event stream:

- `op`: `I`, `U` or `D`.
- `source_sequence`: monotonically increasing sequence within the entity/key scope.
- `event_timestamp`: source event time in UTC.
- `batch_id`: delivery identifier.
- `record_key`: entity business key.

For deterministic replay, order events by `source_sequence` (and use a documented tie-breaker if the source can emit duplicate sequence values). Do not use file arrival order as the CDC ordering contract.

## Warehouse fact grains

### `fact_order_items`

**Grain:** one row per `order_item_id` (one product line on one order).

Measures: `quantity`, `unit_price`, `gross_line_amount` (`quantity * unit_price`). Foreign keys: customer, product, order date, and optionally order status as a dimension/degenerate attribute. This fact answers merchandise sales and product performance questions.

### `fact_payments`

**Grain:** one row per `payment_id` (one payment transaction/event as defined by the source contract).

Measures: `payment_amount`; descriptive keys include payment date and payment method. Retain payment status. Refunds/negative adjustments must be modelled according to explicit source semantics, not inferred from sign alone.

**Important:** do not join `payments` to `order_items` and sum payment amounts at line grain. One order can have multiple items and multiple payment records, multiplying amounts. Keep payment and order-line facts separate; combine only through carefully designed aggregate queries at a shared order/customer/date grain.

## Dimensions

- `dim_customer`: SCD Type 2; surrogate key, business key, effective start/end timestamps, current-row flag, and tracked descriptive attributes. Decide which columns trigger a new version (initially country and name/email only if the business case requires history).
- `dim_product`: product attributes. SCD Type 1 initially unless historical category/name analysis is required; document any later Type 2 change.
- `dim_date`: calendar attributes for order date and payment date.
- `dim_payment_method`: standardised payment method labels. Keep payment status as a transaction attribute unless a separate status dimension adds value.

## Suggested Redshift schemas

- `staging`: transient per-batch load tables.
- `warehouse`: dimensions and facts.
- `analytics`: analyst-facing views/aggregates.
- `audit`: batch ledger, reconciliation results and load history.

## Data quality rules

| Rule | Action |
|---|---|
| Required business key is null | Quarantine |
| Duplicate key + same source sequence + identical payload | Keep one; record duplicate metric |
| Duplicate key + same sequence + conflicting payload | Quarantine and fail/alert according to severity |
| CDC event older than current applied sequence | Ignore as stale; count it |
| Unknown operation code | Quarantine |
| Order item references missing order/product | Quarantine or defer until late-arriving parent resolution policy is applied |
| Payment references missing order | Quarantine/defer; do not silently drop |
| Quantity <= 0 | Reject unless explicit return/correction semantics are defined |
| Payment amount invalid | Quarantine according to source currency and sign contract |
| Order total differs from item totals | Reconciliation exception, not automatic mutation of source values |

## Source-to-target principles

- Preserve source identifiers as business keys; generate warehouse surrogate keys.
- Preserve original event timestamps and normalise operational timestamps to UTC.
- Use order-item `unit_price` for historical merchandise sales, not the current product master price.
- Use separate payment facts for collections and payment outcomes.
- Track `batch_id`, source sequence and load timestamp in curated/warehouse lineage columns where appropriate.
