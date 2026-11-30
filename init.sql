-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS tasks (
    uuid         TEXT PRIMARY KEY,
    folder_path  TEXT NOT NULL,
    project_name TEXT,
    language     TEXT,
    summary      TEXT,
    embedding    vector(384),           -- semantic search vector (384 dims = all-MiniLM-L6-v2)
    status       TEXT DEFAULT 'active',
    created_at   TIMESTAMPTZ DEFAULT NOW(),
    updated_at   TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS chats (
    chat_id        TEXT PRIMARY KEY,
    task_uuid      TEXT REFERENCES tasks(uuid),
    instructions   TEXT,
    result_summary TEXT,
    created_at     TIMESTAMPTZ DEFAULT NOW()
);

-- Vector similarity index (cosine distance — best for sentence embeddings)
CREATE INDEX IF NOT EXISTS idx_tasks_embedding
    ON tasks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 10);                 -- increase 'lists' as your task count grows

-- Keep full-text search as a fallback
CREATE INDEX IF NOT EXISTS idx_tasks_search
    ON tasks USING gin(to_tsvector('english',
        coalesce(project_name,'') || ' ' || coalesce(summary,'')));