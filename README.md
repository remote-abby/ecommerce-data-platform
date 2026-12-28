# E-commerce Analytics Data Platform on AWS

A portfolio-grade batch data engineering project that turns operational e-commerce data into a reliable analytics warehouse using **Amazon S3, AWS Glue (PySpark), Amazon Redshift Serverless, CloudFormation, IAM, KMS and CloudWatch**.

> **Status:** Design-first repository scaffold (v0.1). The architecture, data contracts, SQL model and deployment plan are documented. Infrastructure templates and ETL jobs are intentionally scaffolded rather than presented as production-ready before their permissions, networking and cost assumptions are validated.

## Project goals

- Build a repeatable batch pipeline from raw source files to analytics-ready warehouse tables.
- Demonstrate practical PySpark transformations, data quality checks, incremental processing and dimensional modelling.
- Make deployments reproducible with modular CloudFormation templates.
- Apply least-privilege IAM, encryption at rest/in transit, private networking, observability and cost controls.
- Prove **idempotency**: rerunning the same batch must not duplicate warehouse facts.

## Locked design choices

| Decision | Choice |
|---|---|
| AWS Region | `us-east-1` (N. Virginia) |
| Warehouse | Amazon Redshift Serverless |
| Glue-to-Redshift authentication | IAM database authentication (subject to integration validation) |
| Source data | Synthetic e-commerce data, including explicit CDC events |
| Cost posture | Minimise spend; deploy only when needed and tear down promptly |
| Orchestration | AWS Glue Workflow |
| Data lake formats | CSV/JSON at landing; Parquet in curated layers |

All resource names, account IDs, subnet IDs and other environment-specific values should be supplied through parameters. Do not commit credentials or account-specific secrets.

## Architecture at a glance

```mermaid
flowchart LR
  A[ Synthetic source batches + CDC events ] --> B[S3 raw / immutable]
  B --> C[Glue PySpark: raw to silver]
  C --> D[S3 silver / Parquet]
  D --> E[Glue PySpark: silver to gold]
  E --> F[S3 gold / Parquet]
  F --> G[Glue PySpark: load warehouse]
  G --> H[Redshift staging]
  H --> I[Validate + MERGE]
  I --> J[Redshift warehouse + analytics]
  C -. logs and metrics .-> K[CloudWatch]
  E -. logs and metrics .-> K
  G -. logs and metrics .-> K
  B -. encryption .-> L[KMS]
  D -. encryption .-> L
  F -. encryption .-> L
```

See [docs/02-architecture.md](docs/02-architecture.md) for the detailed design and trust boundaries.

## Repository layout

```text
aws-ecommerce-data-platform/
├── README.md
├── docs/                         # Architecture, contracts, security, operations
├── architecture/                 # Diagrams and permission matrix
├── infrastructure/
│   ├── cloudformation/           # Modular infrastructure templates
│   └── parameters/               # Non-secret environment parameters
├── datasets/
│   ├── source/                   # Generated source snapshots (not committed by default)
│   ├── synthetic_cdc/            # Generated CDC events (not committed by default)
│   └── sample/                   # Tiny safe fixtures for tests
├── src/glue/                     # Glue PySpark job entry points and shared modules
├── sql/                          # Warehouse DDL, MERGE and analytics SQL
├── tests/                        # Unit, integration and data-quality tests
├── scripts/                      # Local generation, validation and deployment helpers
└── screenshots/                  # Evidence captured from a real deployment
```

## Data model and grain

The operational input contract has five entities: customers, products, orders, order items and payments. The warehouse deliberately separates order-line sales from payment transactions:

- `fact_order_items`: **one row per order item**. Use this for product units and merchandise sales.
- `fact_payments`: **one row per payment transaction**. Use this for collected/refunded/failed payment analysis.
- `dim_customer`, `dim_product`, `dim_date`, and `dim_payment_method` provide descriptive context. Customer history is designed for SCD Type 2.

Do not join payment amounts directly into order-item grain and then sum them: an order may have multiple payment records and that can multiply revenue. The detailed contract is in [docs/03-data-model.md](docs/03-data-model.md).

## Pipeline behaviour

1. Land each source delivery under a unique `batch_id` in the raw layer. Raw objects are immutable by convention.
2. Validate required columns and keys; standardise types and timestamps; deduplicate by business key and source sequence; route invalid rows to quarantine.
3. Write curated Parquet to Silver and business aggregates to Gold.
4. Load Redshift staging tables with `batch_id`, validate counts and business rules, then merge into warehouse tables.
5. Write a successful batch audit record only after warehouse merge and reconciliation complete.

Glue bookmarks may help track supported source progress, but they are **not** the CDC log, batch ledger or idempotency mechanism. Those responsibilities are explicit in the data contract and warehouse audit tables.

## Getting started

### Prerequisites

- AWS account with permission to deploy the project resources.
- AWS CLI v2 configured with an authorised identity (prefer IAM Identity Center/SSO or another short-lived credential flow).
- Python 3.11+ for local tooling and tests.
- Docker is optional for local Spark-style development; the first milestone focuses on pure transformation tests and AWS Glue compatibility.

### Local setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp infrastructure/parameters/dev.example.json infrastructure/parameters/dev.json
```

Edit `dev.json` with your own non-secret parameters. It is git-ignored. Never put access keys, passwords or tokens in this file.

### Generate deterministic synthetic data

```bash
python scripts/generate_data.py --output-dir datasets/generated --customers 100 --orders 500 --seed 42
```

The generator produces reproducible CSV snapshots and CDC event files for the five source entities. Generated files are ignored by Git; small test fixtures remain versioned under `datasets/sample/`.

### Run local checks

```bash
python -m pytest
python scripts/validate_repo.py
```

### AWS deployment

Infrastructure deployment is not automated by default in this scaffold. Review [docs/05-infrastructure-deployment.md](docs/05-infrastructure-deployment.md), validate the templates, estimate costs, and deploy one stack at a time. The intended sequence is:

1. KMS keys
2. VPC, private subnets and S3 gateway endpoint
3. S3 data lake bucket
4. IAM runtime roles and policies
5. Redshift Serverless
6. Glue catalog, security configuration, connection and workflow
7. Glue jobs and triggers
8. CloudWatch dashboard, alarms and notifications

The deployment identity is separate from all runtime roles. Do not use the Glue execution role to deploy infrastructure.

## Cost and cleanup

This project is designed to minimise cost, not to run continuously. Redshift Serverless, Glue jobs, CloudWatch logs, KMS keys and network resources can incur charges. Before deployment:

- Set an AWS Budget and billing alert.
- Keep Redshift Serverless base capacity and usage limits conservative where supported.
- Run short test batches, then pause/tear down resources when finished.
- Avoid NAT Gateway unless a demonstrated requirement needs outbound internet access.
- Keep CloudWatch log retention finite and clean temporary Redshift staging objects only after confirming retries/recovery are safe.
- Review the current AWS pricing pages for `us-east-1`; prices change and are not hard-coded in this repository.

See [docs/09-cost-analysis.md](docs/09-cost-analysis.md) and [docs/10-design-decisions.md](docs/10-design-decisions.md).

## Security principles

- S3 Block Public Access enabled; bucket-owner-enforced object ownership; TLS-only bucket policy.
- SSE-KMS for lake data and supported logs; key policies and IAM identity policies both reviewed.
- Separate deployment, Glue execution and Redshift S3 access roles.
- Prefix-scoped S3 permissions; no wildcard administrative permissions in runtime roles.
- Private Redshift workgroup and private subnets; S3 Gateway Endpoint for private S3 access.
- No PII or secrets in logs, sample fixtures or Git history.

## Portfolio evidence to add after a real run

- Architecture diagram and CloudFormation stack outputs.
- Glue job run screenshots and representative CloudWatch logs.
- Redshift table DDL, row counts and reconciliation results.
- A successful run followed by a same-batch rerun showing no duplicate facts.
- A deliberately failing data-quality test routed to quarantine.

Do not add screenshots or claim successful deployment until the corresponding AWS resources have actually been deployed and tested.

## Roadmap

- [x] Establish architecture and repository structure.
- [x] Define source contract and warehouse fact grains.
- [ ] Implement synthetic source and CDC generator.
- [ ] Finalise data dictionary and source-to-target mappings.
- [ ] Implement local transformation and data-quality tests.
- [ ] Complete CloudFormation templates and IAM permission matrix.
- [ ] Deploy foundation and validate encryption/network boundaries.
- [ ] Implement Glue jobs and Redshift merge logic.
- [ ] Add monitoring, recovery tests and cost evidence.

## License and data

The code is intended to be published under the MIT License. All operational data is synthetic. If a public dataset is introduced later, review its license and redistribution terms before committing any raw files.
