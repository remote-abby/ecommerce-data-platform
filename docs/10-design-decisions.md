# 10 — Architecture decision records

## ADR-001: One repository for the complete batch platform

**Decision:** Keep infrastructure, ETL, SQL, tests, docs and sample data in one repository.  
**Reason:** A reviewer can follow the complete data path and reproduce the project without switching repositories.  
**Trade-off:** Keep directories modular and avoid coupling unrelated deployment stacks.

## ADR-002: Synthetic data as the initial source

**Decision:** Generate deterministic synthetic source snapshots and CDC events.  
**Reason:** Reproducible tests, no redistribution/licensing issue, and precise control over late, duplicate and invalid events.  
**Trade-off:** Synthetic data is less realistic than a large public production-shaped dataset; document its limitations.

## ADR-003: Separate order-line and payment facts

**Decision:** Model `fact_order_items` and `fact_payments` independently.  
**Reason:** Orders can have multiple lines and multiple payment transactions; combining them at line grain multiplies measures.  
**Trade-off:** Cross-domain reporting requires aggregation to a common grain before joining.

## ADR-004: Glue Workflow for orchestration

**Decision:** Use Glue Workflow for the batch sequence.  
**Reason:** It is native to the selected Glue job platform and avoids introducing Airflow into this project.  
**Trade-off:** Orchestration capabilities are narrower than a general-purpose scheduler.

## ADR-005: Redshift Serverless

**Decision:** Use Redshift Serverless for the portfolio warehouse.  
**Reason:** Avoid managing a continuously provisioned cluster.  
**Trade-off:** Usage-based cost still requires guardrails and deliberate teardown; measure actual behaviour.

## ADR-006: IAM database authentication for Glue-to-Redshift

**Decision:** Target IAM database authentication rather than a long-lived database password.  
**Reason:** Reduce static secret handling.  
**Trade-off:** Validate connector compatibility, database user provisioning and exact IAM actions in the chosen Glue/Redshift configuration before implementation.
