# 01 — Business requirements

## Business problem

An online retailer receives periodic operational extracts for customers, products, orders, order items and payments. Analysts need consistent reporting on sales, product performance, customer purchasing behaviour and payment outcomes. Source deliveries may contain duplicates, late-arriving updates, invalid values and out-of-order CDC events.

## Users and decisions

- **Commercial analysts:** daily merchandise sales, units sold and product/category performance.
- **Finance analysts:** payment collections, failed payments and refunds, reconciled separately from order-line sales.
- **Customer analytics:** customer lifetime and repeat-purchase metrics with historical customer attributes.
- **Data engineering:** freshness, row counts, rejected records, job duration and replay status.

## Functional requirements

1. Ingest five entities: customers, products, orders, order items and payments.
2. Preserve original deliveries in a raw landing layer.
3. Validate schema, required fields, keys, referential integrity and business rules.
4. Deduplicate and apply CDC events deterministically using source sequence/version.
5. Retain rejected records with reason codes and batch lineage.
6. Produce curated Parquet datasets and Redshift warehouse tables.
7. Support incremental processing, late-arriving events and safe replay.
8. Reconcile source, curated and warehouse counts and monetary totals.
9. Expose daily revenue, customer purchase summary and product sales summary.
10. Emit operational logs, metrics and actionable alarms.

## Non-functional requirements

- Least-privilege runtime access and separation of duties.
- Encryption at rest and TLS in transit.
- Private warehouse connectivity; no public data bucket.
- Idempotent batch processing and auditable recovery.
- Cost-aware deployment suitable for a portfolio demonstration.
- Infrastructure and SQL version-controlled; no credentials in source control.

## Explicit scope boundaries

- Batch pipeline only; no Kafka, Kinesis, EMR, Flink, Lambda or Airflow in this project.
- Synthetic data is the initial source, including explicit CDC operation and sequence fields.
- Glue Workflow provides orchestration.
- No production SLA or claim of enterprise-scale throughput is made without measured evidence.
