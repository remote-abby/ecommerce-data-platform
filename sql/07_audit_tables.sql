CREATE TABLE IF NOT EXISTS audit.pipeline_batch (
    batch_id          VARCHAR(128) NOT NULL,
    pipeline_name     VARCHAR(128) NOT NULL,
    status            VARCHAR(32) NOT NULL,
    started_at        TIMESTAMP NOT NULL,
    completed_at      TIMESTAMP,
    records_read      BIGINT,
    records_written   BIGINT,
    records_rejected  BIGINT,
    error_summary     VARCHAR(2048)
);
