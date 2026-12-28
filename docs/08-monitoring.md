# 08 — Monitoring and operations

## Logs

Use structured JSON logs with `pipeline_name`, `job_name`, `job_run_id`, `batch_id`, `entity`, `status`, elapsed time and aggregate record counts. Avoid source row payloads and personally identifying information.

Candidate log groups (confirm exact naming/configuration for the selected Glue version before pre-creating them):

- `/aws-glue/jobs/error`
- `/aws-glue/jobs/output`
- `/aws-glue/ecommerce/pipeline`
- `/aws-glue/ecommerce/data-quality`

Set explicit retention. Configure KMS encryption only where the target log-group/service configuration supports it.

## Metrics and alarms

| Signal | Example alarm condition | Response |
|---|---|---|
| Glue job failure | Any production/demo workflow job fails | Inspect run ID and error summary; retry only after checking idempotency |
| Rejected-row ratio | Above configured threshold | Inspect quarantine reason distribution; block batch if critical |
| Data freshness | No successful batch by expected cutoff | Check source delivery, workflow state and upstream failures |
| Reconciliation mismatch | Any material count/amount mismatch | Do not mark batch successful; investigate and replay |
| Runtime regression | Duration exceeds baseline threshold | Compare input volume, Spark stages, skew and resource configuration |
| Redshift usage | Usage approaches configured budget/limit | Stop test workload and review capacity/query behaviour |

Use SNS only if a real notification endpoint is configured and verified. Avoid creating an email subscription that is never confirmed.
