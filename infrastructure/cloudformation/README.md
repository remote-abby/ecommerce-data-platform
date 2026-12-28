# CloudFormation templates

Templates are introduced in dependency order. At this scaffold stage, the YAML files are intentionally minimal valid CloudFormation shells with parameters/outputs to reserve stack boundaries. Do not mistake a shell for a deployable platform. Each template must be completed and validated against current AWS resource schemas before deployment.

| File | Planned resources |
|---|---|
| `01-kms.yaml` | Customer-managed symmetric data and log keys, aliases, key policies |
| `02-network.yaml` | VPC, two private subnets, route tables, S3 Gateway Endpoint, security groups |
| `03-storage.yaml` | S3 bucket, encryption, versioning, public access blocks, lifecycle and TLS policy |
| `04-iam.yaml` | Glue execution role, Redshift S3 role, scoped policies |
| `05-redshift.yaml` | Redshift Serverless namespace/workgroup and role association |
| `06-glue-platform.yaml` | Catalog database, Glue security configuration, connection and workflow |
| `07-glue-jobs.yaml` | Glue jobs and conditional workflow triggers |
| `08-monitoring.yaml` | Dashboard, alarms and optional SNS topic |
