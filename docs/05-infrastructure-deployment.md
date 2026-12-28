# 05 — Infrastructure deployment plan

## Stack boundaries and order

| Order | Template | Owns | Depends on |
|---:|---|---|---|
| 1 | `01-kms.yaml` | Data and log KMS keys/aliases | Account/region only |
| 2 | `02-network.yaml` | VPC, two private subnets, route tables, S3 gateway endpoint, security groups | None |
| 3 | `03-storage.yaml` | S3 bucket, encryption, versioning, public access blocks, lifecycle, bucket policy | KMS |
| 4 | `04-iam.yaml` | Glue execution role and Redshift S3 access role | KMS, bucket ARN, network identifiers as required |
| 5 | `05-redshift.yaml` | Redshift Serverless namespace/workgroup, subnet/security configuration, role association | Network, KMS, Redshift role |
| 6 | `06-glue-platform.yaml` | Catalog database, Glue security configuration, Redshift connection, workflow | Storage, network, IAM, Redshift |
| 7 | `07-glue-jobs.yaml` | Glue jobs and workflow triggers | Glue platform; job scripts already uploaded to S3 |
| 8 | `08-monitoring.yaml` | Dashboard, alarms, SNS topic/subscription | Job names/metrics and relevant resource identifiers |

Use CloudFormation outputs and parameters to pass resource identifiers between stacks. Avoid circular exports. Where a role policy needs a bucket ARN and the bucket policy needs the role ARN, create the bucket first, then the role, then update the bucket policy in a later stack or use a non-circular policy structure.

## Deployment phases

### Phase 0 — design and local validation

- Confirm source contract, fact grains, SCD policy and batch semantics.
- Generate synthetic files and validate the contract locally.
- Finalise the IAM access matrix from actual job I/O.
- Validate CloudFormation templates and estimate regional costs.

### Phase 1 — foundation

- Deploy KMS keys.
- Deploy VPC and private networking.
- Deploy S3 bucket and verify public access is blocked, encryption is enforced and TLS is required.

### Phase 2 — runtime identities and warehouse

- Deploy Glue and Redshift roles with minimum permissions.
- Deploy Redshift Serverless in private subnets.
- Validate the Redshift IAM role association and database authentication path.
- Create SQL schemas and grants using version-controlled SQL.

### Phase 3 — Glue platform and ETL

- Upload reviewed job scripts to the scripts prefix.
- Create Glue Catalog/security configuration/connection/workflow.
- Deploy jobs and triggers.
- Run a small synthetic batch, inspect logs and verify S3/Redshift results.

### Phase 4 — operational hardening

- Add reconciliation, idempotent rerun, late-arrival and failure-recovery tests.
- Add metrics, dashboard and alarms.
- Measure job duration, data volume and Redshift usage; tune only from observed evidence.

## Template validation and deployment commands

```bash
aws sts get-caller-identity
aws cloudformation validate-template --template-body file://infrastructure/cloudformation/01-kms.yaml
```

After templates are complete and reviewed, deploy each stack explicitly with `aws cloudformation deploy` and the correct capabilities/parameters. Do not run a blanket deployment script until dependencies and rollback behaviour have been tested.

## Teardown

Delete dependent stacks in reverse order. Empty the S3 bucket only after confirming the data is disposable and any versioned objects are handled. KMS keys should generally be scheduled for deletion only after all encrypted data and dependent resources are intentionally retired. Check for retained resources, snapshots, log groups and outstanding charges after stack deletion.
