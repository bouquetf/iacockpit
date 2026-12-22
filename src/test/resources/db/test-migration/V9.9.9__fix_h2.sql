-- H2 TEXT mapping fix
ALTER TABLE idempotency_keys ALTER COLUMN response_body CLOB;
ALTER TABLE idempotency_keys ALTER COLUMN response_headers CLOB;
