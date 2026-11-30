CREATE TABLE tender_documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tender_id UUID NOT NULL REFERENCES tenders(id),
    ingestion_run_id TEXT NOT NULL,
    ingestion_file_id TEXT NOT NULL,
    original_name TEXT NOT NULL,
    detected_type TEXT NOT NULL CHECK (detected_type IN ('pdf', 'docx')),
    artifact_path TEXT NOT NULL CHECK (artifact_path LIKE 'files/%'),
    size_bytes BIGINT NOT NULL CHECK (size_bytes >= 0),
    sha256 TEXT NOT NULL CHECK (sha256 ~ '^[a-f0-9]{64}$'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT tender_documents_ingestion_unique
        UNIQUE (tender_id, ingestion_run_id, ingestion_file_id)
);