-- Run as the application database owner (NOT as runtime role).
-- Create portal_runtime as a LOGIN role first, with a unique password.
BEGIN;
CREATE SCHEMA portal;
REVOKE ALL ON SCHEMA portal FROM PUBLIC;
CREATE TABLE portal.users (
    id uuid PRIMARY KEY,
    username text NOT NULL UNIQUE,
    password_hash text NOT NULL,
    role text NOT NULL CHECK (role IN ('member','board','chair','system_admin')),
    active boolean NOT NULL DEFAULT true
);
CREATE TABLE portal.sessions (
    token_hash bytea PRIMARY KEY CHECK (octet_length(token_hash)=32),
    user_id uuid NOT NULL REFERENCES portal.users(id),
    expires_at timestamptz NOT NULL,
    revoked_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX sessions_expiry ON portal.sessions(expires_at);
CREATE TABLE portal.content_routes (
    content_path text NOT NULL CHECK (content_path IN ('loadcontent','loadscript')),
    content_key text NOT NULL,
    action_key text NOT NULL,
    requires_auth boolean NOT NULL,
    required_role text CHECK (required_role IN ('member','board','chair','system_admin')),
    enabled boolean NOT NULL DEFAULT true,
    PRIMARY KEY (content_path, content_key, action_key),
    CHECK (requires_auth OR required_role IS NULL)
);
INSERT INTO portal.content_routes(content_path, content_key, action_key, requires_auth)
VALUES ('loadscript','auth','login',false),
       ('loadcontent','auth','session',true),
       ('loadscript','auth','logout',true),
       ('loadscript','auth','refresh',true);
REVOKE ALL ON ALL TABLES IN SCHEMA portal FROM PUBLIC;
GRANT USAGE ON SCHEMA portal TO portal_runtime;
GRANT SELECT ON portal.content_routes, portal.users TO portal_runtime;
GRANT SELECT, INSERT, UPDATE ON portal.sessions TO portal_runtime;
COMMIT;
