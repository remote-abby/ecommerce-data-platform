# 04 — IAM and security design

## Identities are separate

| Identity | Trust / principal | Purpose | Must not do |
|---|---|---|---|
| Deployment principal | Human/CI identity, preferably short-lived SSO credentials | Deploy CloudFormation and pass named service roles | Run ETL or access all customer data by default |
| Glue execution role | `glue.amazonaws.com` | Read/write specific S3 prefixes, use catalog/KMS/logs, create required ENIs, connect to Redshift | Create arbitrary infrastructure or administer IAM |
| Redshift S3 access role | `redshift.amazonaws.com` | Read/write only the Redshift temporary S3 staging prefix and use its KMS key | Read raw business datasets or manage Glue |
| Analyst database identity | Redshift database user/group or supported federated identity | Read approved analytics objects | Modify staging, warehouse or audit tables |

## Permission derivation method

Do not start with a broad managed policy and trim it later. Derive actions from each job's read/write contract:

1. List every S3 prefix read and written by each job.
2. Identify whether the operation needs `GetObject`, `PutObject`, `ListBucket` (with prefix condition), multipart upload actions, or delete permissions. Avoid delete unless a documented cleanup process needs it.
3. Identify KMS operations required for reads/writes and the encryption context/service constraints supported by the selected service.
4. Add Glue Catalog actions only for databases/tables the jobs actually access.
5. Add CloudWatch Logs actions for the job log groups.
6. Add EC2 ENI permissions required by Glue VPC jobs, scoped as tightly as AWS supports for the chosen implementation.
7. Add Redshift connection/authentication actions only after the chosen Glue connector and IAM database authentication flow are validated.
8. Keep Redshift's S3 service role separate from the Glue role.

## KMS approach

Create two symmetric customer-managed keys:

- Data key: S3 data lake, Glue temporary data and Redshift S3 staging only where the integration supports the selected key configuration.
- Logs key: CloudWatch log groups where supported.

The key policy should enable account-level IAM delegation and explicitly support required service principals/conditions. IAM policies alone do not override a restrictive key policy. Validate each service's exact KMS integration and encryption-context requirements before locking policies. Enable automatic key rotation where supported. Key deletion has a waiting period and can make encrypted data permanently inaccessible; do not schedule deletion during normal teardown without understanding the consequences.

## Deployment permissions

The deployer needs CloudFormation stack operations and resource-create permissions for the templates being deployed. `iam:PassRole` should name only the Glue and Redshift service roles and use `iam:PassedToService` conditions where supported. The deployer role is an environment prerequisite, not a resource created by the application runtime-role stack.

## Logging and secrets

- Never log full records, email addresses, payment references or credentials.
- Use batch/run IDs and aggregate counts for observability.
- Do not put secrets in CloudFormation parameters, GitHub Actions logs or source files.
- If a credential is genuinely required, use Secrets Manager or a supported IAM/federated authentication mechanism; this project intends IAM database authentication for Glue-to-Redshift.
