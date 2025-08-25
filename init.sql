-- Initialize database for Morpheus Dream Backend
-- This script runs when the PostgreSQL container is first created

-- Create extensions if needed
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- The tables will be created by Alembic migrations
-- This file ensures the database is ready for the application
