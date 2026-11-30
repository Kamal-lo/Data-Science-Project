CREATE TABLE tenders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source TEXT NOT NULL,
    source_ref_id TEXT NOT NULL,
    reference TEXT,
    buyer_name TEXT,
    subject TEXT,
    procedure_type TEXT,
    source_url TEXT,
    submission_deadline TIMESTAMPTZ,
    bid_bond_mad NUMERIC(15, 2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT tenders_source_ref_unique UNIQUE (source, source_ref_id)
);