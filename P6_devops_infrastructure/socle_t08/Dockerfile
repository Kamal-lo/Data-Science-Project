FROM python:3.12-slim
WORKDIR /code
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*
COPY P6_devops_infrastructure/socle_t08/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY P6_devops_infrastructure/socle_t08/app ./app
COPY shared/schemas/company_profile_model.py ./shared/schemas/company_profile_model.py
COPY P2_nlp_extraction/__init__.py ./P2_nlp_extraction/__init__.py
COPY P2_nlp_extraction/document_ingestion ./P2_nlp_extraction/document_ingestion
COPY P2_nlp_extraction/scripts/ocr_common.py ./P2_nlp_extraction/scripts/ocr_common.py