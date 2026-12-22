-- Historical keys remain reserved. Their original actor cannot be verified.
ALTER TABLE idempotency_keys ADD COLUMN actor_id VARCHAR(255);
