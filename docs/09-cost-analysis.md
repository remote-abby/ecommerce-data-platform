# 09 — Cost analysis and guardrails

The target is a low-cost, short-lived portfolio environment. There is no claim that the architecture is free: managed services, logs, storage, KMS keys and network resources can incur charges.

## Cost-sensitive choices

- Redshift Serverless rather than a continuously provisioned cluster; still monitor compute and storage charges.
- No NAT Gateway in the initial network design.
- Small synthetic data and short Glue runs.
- Finite CloudWatch log retention.
- S3 lifecycle for temporary staging only after retry/recovery behaviour is tested.
- Deploy for a focused session and tear down nonessential resources afterwards.

## Before each deployment

1. Check current AWS pricing for `us-east-1` and the selected Glue/Redshift configuration.
2. Create an AWS Budget and billing notifications.
3. Confirm Redshift Serverless capacity/usage guardrails available in the account and region.
4. Estimate S3, CloudWatch, KMS and networking costs.
5. Define a teardown time and owner.

## Do not assume

- Redshift Serverless has no cost when idle.
- KMS keys, CloudWatch logs or VPC endpoints are always free.
- Deleting a CloudFormation stack removes every retained object or data version.
- Lifecycle expiration is safe for temporary files while a job may still need retry/recovery access.

Record actual spend and run duration in this document after a real deployment; distinguish estimates from measured bills.
