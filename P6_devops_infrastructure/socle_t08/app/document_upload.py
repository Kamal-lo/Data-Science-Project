from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

from fastapi import HTTPException, UploadFile

from P2_nlp_extraction.document_ingestion import IngestionLimits, ingest_path
from P2_nlp_extraction.document_ingestion.models import IngestionFailure
from P2_nlp_extraction.document_ingestion.safety import safe_relative


def ingest_upload(upload: UploadFile, tender_id: UUID) -> dict:
    limits = IngestionLimits()
    filename = upload.filename or ""

    try:
        if (
            not filename
            or "/" in filename
            or "\\" in filename
            or safe_relative(filename, limits) != filename
        ):
            raise ValueError("Nom de fichier non valide.")
    except (IngestionFailure, ValueError) as exc:
        raise HTTPException(
            status_code=422, detail="Nom de fichier non valide."
        ) from exc

    with TemporaryDirectory() as directory:
        source = Path(directory) / filename
        size = 0
        with source.open("wb") as destination:
            while chunk := upload.file.read(1024 * 1024):
                size += len(chunk)
                if size > limits.max_source_bytes:
                    raise HTTPException(
                        status_code=413, detail="Fichier trop volumineux."
                    )
                destination.write(chunk)

        result = ingest_path(source, dce_id=str(tender_id), limits=limits)

    if result["status"] == "failed":
        raise HTTPException(status_code=500, detail="Échec de l’ingestion P2.")

    if not any(item["eligible_for_t24"] for item in result["files"]):
        raise HTTPException(
            status_code=422, detail="Aucun PDF ou DOCX exploitable dans le dépôt."
        )

    return result