-- Initial staging contracts. Add explicit distribution/sort strategy after volume tests.
CREATE TABLE IF NOT EXISTS staging.order_items_batch (
    batch_id          VARCHAR(128) NOT NULL,
    order_item_id     BIGINT NOT NULL,
    order_id          BIGINT NOT NULL,
    product_id        BIGINT NOT NULL,
    quantity          INTEGER NOT NULL,
    unit_price        DECIMAL(18,2) NOT NULL,
    source_sequence   BIGINT,
    loaded_at         TIMESTAMP DEFAULT GETDATE()
);

CREATE TABLE IF NOT EXISTS staging.payments_batch (
    batch_id          VARCHAR(128) NOT NULL,
    payment_id        BIGINT NOT NULL,
    order_id          BIGINT NOT NULL,
    payment_date      TIMESTAMP,
    payment_method    VARCHAR(64),
    payment_amount    DECIMAL(18,2) NOT NULL,
    payment_status    VARCHAR(32),
    source_sequence   BIGINT,
    loaded_at         TIMESTAMP DEFAULT GETDATE()
);
