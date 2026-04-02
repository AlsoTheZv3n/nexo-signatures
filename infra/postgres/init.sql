-- Initial database setup for NEXO Signatures
-- This runs automatically when the postgres container starts for the first time.

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
