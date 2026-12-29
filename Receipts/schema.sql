CREATE TABLE payments (
    id SERIAL PRIMARY KEY,
    email TEXT NOT NULL,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    receipt_sent_at timestamptz
);


CREATE TABLE outbox (
    id         SERIAL PRIMARY KEY,
    payment_id INT NOT NULL UNIQUE REFERENCES payments(id),
    delivered   BOOLEAN NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now()
);