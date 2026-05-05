CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE uploaded_files (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  stored_name   TEXT NOT NULL,
  original_name VARCHAR(255),
  mime_type     VARCHAR(80),
  size_bytes    BIGINT,
  checksum      VARCHAR(64),
  created_at    TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE conversion_jobs (
  id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_file_id      UUID REFERENCES uploaded_files(id) ON DELETE CASCADE,
  type                VARCHAR(15) NOT NULL,
  status              VARCHAR(10) NOT NULL DEFAULT 'done',
  output_stored_name  TEXT,
  output_display_name VARCHAR(255),
  output_size_bytes   BIGINT,
  warnings            JSONB DEFAULT '[]',
  error_msg           TEXT,
  config              JSONB,
  expires_at          TIMESTAMPTZ DEFAULT NOW() + INTERVAL '24 hours',
  created_at          TIMESTAMPTZ DEFAULT NOW()
);
