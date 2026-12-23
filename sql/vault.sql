-- Run in the separate vault database as its owner.
-- Create vault_reader as a LOGIN role first, with a DIFFERENT password.
BEGIN;
CREATE SCHEMA vault;
REVOKE ALL ON SCHEMA vault FROM PUBLIC;
CREATE TABLE vault.encryption_keys (
    version bigint PRIMARY KEY CHECK (version > 0),
    wrapped_key bytea NOT NULL CHECK (octet_length(wrapped_key) = 60),
    active boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX one_active_key ON vault.encryption_keys(active) WHERE active;
REVOKE ALL ON ALL TABLES IN SCHEMA vault FROM PUBLIC;
GRANT USAGE ON SCHEMA vault TO vault_reader;
GRANT SELECT ON vault.encryption_keys TO vault_reader;
COMMIT;
