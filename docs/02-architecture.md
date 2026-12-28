# 02 — Architecture and trust boundaries

## Logical flow

1. A local generator creates source snapshots and CDC event files with a stable `batch_id`.
2. Files are uploaded to S3 `raw/` prefixes. Raw is immutable by application convention; a new delivery creates a new batch path.
3. `raw_to_silver` validates schemas, normalises types, applies deterministic deduplication and CDC rules, and writes Parquet to `silver/`. Invalid rows go to `quarantine/` with reason codes.
4. `silver_to_gold` builds conformed business datasets and reporting aggregates in `gold/`.
5. `gold_to_redshift` stages the batch in Redshift, validates it, merges dimensions/facts and writes an audit completion record only after reconciliation succeeds.
6. Glue Workflow coordinates jobs. CloudWatch captures logs, metrics and alarms.

## S3 layout

```text
s3://<bucket>/
  raw/<entity>/ingestion_date=YYYY-MM-DD/batch_id=<id>/...
  silver/<entity>/ingestion_date=YYYY-MM-DD/...
  gold/<dataset>/business_date=YYYY-MM-DD/...
  quarantine/<entity>/ingestion_date=YYYY-MM-DD/batch_id=<id>/...
  scripts/glue/...
  temp/redshift/...
  audit/manifests/...
  audit/pipeline_runs/...
```

`ingestion_date` records when the platform received data. `business_date` records the business event date. Do not substitute one for the other. Partition only where query patterns and file sizes justify it; avoid high-cardinality partitions such as customer IDs.

## AWS service responsibilities

| Service | Responsibility | Main boundary |
|---|---|---|
| S3 | Raw, Silver, Gold, quarantine, scripts and temporary staging | Private bucket, prefix-scoped roles, SSE-KMS |
| KMS | Customer-managed encryption keys | Key policy + IAM permissions; separate data/log keys |
| Glue | Spark ETL, Data Catalog and workflow | Dedicated Glue execution role and private ENIs |
| Redshift Serverless | Staging, warehouse, analytics and audit schemas | Private workgroup; database privileges separate from IAM |
| CloudWatch | Job logs, custom metrics, alarms and dashboard | Finite retention; avoid sensitive payload logging |
| CloudFormation | Repeatable infrastructure deployment | Deployment identity distinct from runtime roles |
| VPC | Private Glue/Redshift network path | Private subnets, security groups, S3 Gateway Endpoint |

## Network design

- One VPC with at least two private subnets in distinct Availability Zones for Redshift Serverless subnet configuration.
- S3 Gateway VPC Endpoint associated with the private route tables.
- Redshift Serverless workgroup has no public accessibility.
- Glue security group permits required outbound connectivity to the Redshift security group on the database port; Spark worker communication rules must follow the selected Glue version's documented VPC requirements.
- Redshift security group accepts database traffic only from the Glue security group (and a separately approved temporary admin path if one is later added).
- No NAT Gateway in the initial design. Add NAT or interface endpoints only when a concrete dependency requires them and after cost review.

## Security and data handling

- S3 Block Public Access, Bucket owner enforced, TLS-only bucket policy and SSE-KMS.
- Separate KMS keys for data and logs where supported by the selected services/configuration.
- Glue execution role reads raw, writes curated/quarantine, writes logs, accesses the catalog, uses KMS and creates/uses required ENIs.
- Redshift service role is limited to its S3 staging prefix and required KMS operations.
- Deployment principal may create infrastructure and pass only the exact service roles to the intended AWS services.
- Logs contain batch IDs, run IDs, counts and status; never raw customer PII, payment details, credentials or full source rows.

## Reliability model

A batch is identified by `batch_id`. The audit ledger records `STARTED`, then `SUCCEEDED` only after all target merges and reconciliation checks pass; failures are recorded as `FAILED` with a safe error summary. Staging tables include `batch_id`. A retry may reload staging for the same batch, but warehouse merge keys and audit state prevent duplicate facts. A partially completed run must be recoverable without assuming that a Glue bookmark represents a committed warehouse transaction.

## Architecture diagram

The README includes the logical data flow. A more detailed AWS icon diagram should be added after the service/network design is validated; avoid publishing a diagram that implies resources have been deployed when they have not.
