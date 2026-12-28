-- Fact grains are intentionally separate to avoid payment/order-line fan-out.
CREATE TABLE IF NOT EXISTS warehouse.fact_order_items (
    order_item_id     BIGINT NOT NULL,
    order_id          BIGINT NOT NULL,
    customer_sk       BIGINT,
    product_sk        BIGINT,
    order_date        DATE,
    quantity          INTEGER NOT NULL,
    unit_price        DECIMAL(18,2) NOT NULL,
    gross_line_amount DECIMAL(18,2) NOT NULL,
    batch_id          VARCHAR(128) NOT NULL,
    source_sequence   BIGINT,
    loaded_at         TIMESTAMP DEFAULT GETDATE()
);

CREATE TABLE IF NOT EXISTS warehouse.fact_payments (
    payment_id        BIGINT NOT NULL,
    order_id          BIGINT NOT NULL,
    payment_date      TIMESTAMP,
    payment_method_sk BIGINT,
    payment_amount    DECIMAL(18,2) NOT NULL,
    payment_status    VARCHAR(32),
    batch_id          VARCHAR(128) NOT NULL,
    source_sequence   BIGINT,
    loaded_at         TIMESTAMP DEFAULT GETDATE()
);
