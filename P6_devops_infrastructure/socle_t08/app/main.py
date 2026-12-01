import redis
from fastapi import FastAPI, File, HTTPException, UploadFile
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
from uuid import UUID, uuid4

from app.company_repository import insert_company
from app.config import settings
from app.document_upload import ingest_upload
from shared.schemas.company_profile_model import EntrepriseProfile

app = FastAPI(title="Plateforme IA - Marchés publics")
engine = create_engine(settings.database_url, pool_pre_ping=True)


@app.get("/health")
def health():
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()
        db_ok = conn.execute(text("SELECT 1")).scalar() == 1
    redis_ok = redis.from_url(settings.redis_url).ping()
    return {"db": db_ok, "redis": redis_ok}


@app.get("/tenders")
def list_tenders():
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT id, reference, buyer_name, subject, submission_deadline
                FROM tenders
                ORDER BY created_at DESC, id DESC
                LIMIT 20
            """)
        ).mappings()
        return [dict(row) for row in rows]


@app.post("/companies", status_code=201)
def create_company(profile: EntrepriseProfile):
    try:
        with engine.begin() as conn:
            insert_company(conn, profile)
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=409,
                detail="Une valeur unique du profil est déjà utilisée.",
            ) from exc
        raise

    return {"id": profile.id}

@app.post("/tenders/{id}/documents", status_code=201)
def upload_tender_documents(id: UUID, file: UploadFile = File(...)):
    with engine.connect() as conn:
        tender = conn.execute(
            text("SELECT id FROM tenders WHERE id = :id"),
            {"id": id},
        ).scalar_one_or_none()

    if tender is None:
        raise HTTPException(status_code=404, detail="Marché introuvable.")

    result = ingest_upload(file, id)
    documents = [
        {
            "id": uuid4(),
            "tender_id": id,
            "ingestion_run_id": result["run_id"],
            "ingestion_file_id": item["file_id"],
            "original_name": item["original_name"],
            "detected_type": item["detected_type"],
            "artifact_path": item["artifact_path"],
            "size_bytes": item["size_bytes"],
            "sha256": item["sha256"],
        }
        for item in result["files"]
        if item["eligible_for_t24"]
    ]

    try:
        with engine.begin() as conn:
            conn.execute(
                text("""
                    INSERT INTO tender_documents (
                        id, tender_id, ingestion_run_id, ingestion_file_id,
                        original_name, detected_type, artifact_path,
                        size_bytes, sha256
                    )
                    VALUES (
                        :id, :tender_id, :ingestion_run_id, :ingestion_file_id,
                        :original_name, :detected_type, :artifact_path,
                        :size_bytes, :sha256
                    )
                """),
                documents,
            )
    except IntegrityError as exc:
        if getattr(exc.orig, "sqlstate", None) == "23503":
            raise HTTPException(
                status_code=404, detail="Marché introuvable."
            ) from exc
        raise

    return {
        "run_id": result["run_id"],
        "status": result["status"],
        "documents": [
            {"id": document["id"], "original_name": document["original_name"]}
            for document in documents
        ],
    }