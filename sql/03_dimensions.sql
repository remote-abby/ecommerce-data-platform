-- Starter DDL. Expand attributes and constraints as the source contract is finalised.
CREATE TABLE IF NOT EXISTS warehouse.dim_customer (
    customer_sk       BIGINT IDENTITY(1,1),
    customer_id       VARCHAR(128) NOT NULL,
    first_name        VARCHAR(128),
    last_name         VARCHAR(128),
    email             VARCHAR(320),
    country           VARCHAR(128),
    effective_from    TIMESTAMP NOT NULL,
    effective_to      TIMESTAMP NOT NULL,
    is_current        BOOLEAN NOT NULL,
    source_sequence   BIGINT,
    loaded_at         TIMESTAMP DEFAULT GETDATE()
);

CREATE TABLE IF NOT EXISTS warehouse.dim_product (
    product_sk        BIGINT IDENTITY(1,1),
    product_id        VARCHAR(128) NOT NULL,
    product_name      VARCHAR(256),
    category          VARCHAR(128),
    is_current        BOOLEAN NOT NULL DEFAULT TRUE,
    loaded_at         TIMESTAMP DEFAULT GETDATE()
);

CREATE TABLE IF NOT EXISTS warehouse.dim_payment_method (
    payment_method_sk BIGINT IDENTITY(1,1),
    payment_method    VARCHAR(64) NOT NULL
);
