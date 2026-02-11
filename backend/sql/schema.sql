CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE IF NOT EXISTS source_coverage (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_name TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN ('federal', 'state', 'local')),
    jurisdiction_code TEXT,
    jurisdiction_name TEXT NOT NULL,
    support_status TEXT NOT NULL CHECK (support_status IN ('supported', 'partial', 'not_supported')),
    notes TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS legislative_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_type TEXT NOT NULL CHECK (source_type IN ('federal', 'state', 'local')),
    source_system TEXT NOT NULL,
    source_identifier TEXT NOT NULL,
    jurisdiction_level TEXT NOT NULL CHECK (jurisdiction_level IN ('federal', 'state', 'local')),
    jurisdiction_code TEXT NOT NULL,
    jurisdiction_name TEXT NOT NULL,
    identifier TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT,
    status TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    introduced_at DATE,
    source_url TEXT NOT NULL,
    full_text_url TEXT,
    text_excerpt TEXT,
    content_text TEXT,
    tags TEXT[] NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    search_vector tsvector GENERATED ALWAYS AS (
        setweight(to_tsvector('english', coalesce(title, '')), 'A') ||
        setweight(to_tsvector('english', coalesce(summary, '')), 'B') ||
        setweight(to_tsvector('english', coalesce(content_text, '')), 'C')
    ) STORED,
    UNIQUE (source_type, source_system, source_identifier)
);

CREATE INDEX IF NOT EXISTS idx_legislative_items_search ON legislative_items USING GIN(search_vector);
CREATE INDEX IF NOT EXISTS idx_legislative_items_updated_at ON legislative_items(updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_legislative_items_jurisdiction ON legislative_items(jurisdiction_level, jurisdiction_code);
CREATE INDEX IF NOT EXISTS idx_legislative_items_status ON legislative_items(status);

CREATE TABLE IF NOT EXISTS item_actions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    item_id UUID NOT NULL REFERENCES legislative_items(id) ON DELETE CASCADE,
    action_date DATE,
    action_text TEXT NOT NULL,
    source_url TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS saved_searches (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email TEXT NOT NULL,
    name TEXT NOT NULL,
    query TEXT NOT NULL,
    levels TEXT[] NOT NULL DEFAULT '{}',
    states TEXT[] NOT NULL DEFAULT '{}',
    locals TEXT[] NOT NULL DEFAULT '{}',
    statuses TEXT[] NOT NULL DEFAULT '{}',
    frequency TEXT NOT NULL CHECK (frequency IN ('daily', 'weekly')),
    last_run_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS saved_search_hits (
    saved_search_id UUID NOT NULL REFERENCES saved_searches(id) ON DELETE CASCADE,
    item_id UUID NOT NULL REFERENCES legislative_items(id) ON DELETE CASCADE,
    first_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (saved_search_id, item_id)
);

CREATE TABLE IF NOT EXISTS ingestion_runs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('running', 'completed', 'failed')),
    started_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at TIMESTAMPTZ,
    processed_count INTEGER NOT NULL DEFAULT 0,
    error_message TEXT
);
