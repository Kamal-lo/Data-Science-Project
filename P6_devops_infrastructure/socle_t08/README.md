# Plateforme IA - Marchés publics (socle)

    cp .env.example .env
    docker compose up --build

Vérifications :
- http://localhost:8000/health  -> {"db": true, "redis": true}
- http://localhost:8000/docs

## T22 — API de base

Sur une base neuve, appliquer les scripts dans cet ordre :

1. `shared/schemas/company_profile.sql`
2. `sql/001_tenders.sql`
3. `sql/002_tender_documents.sql`
4. `sql/003_qualification_issuer_optional.sql`

Si le schéma T07 est déjà installé, appliquer seulement le script `003`
depuis `socle_t08`, avec le service `db` démarré :

```powershell
Get-Content -Encoding UTF8 .\sql\003_qualification_issuer_optional.sql |
    docker compose exec -T db sh -c 'psql -v ON_ERROR_STOP=1 -U $POSTGRES_USER -d $POSTGRES_DB'
```

Le script permet de créer un profil dont certaines qualifications
n'indiquent pas l'organisme de délivrance.

Les routes sont disponibles dans Swagger à l'adresse `http://localhost:8000/docs`.

- `GET /tenders` renvoie les 20 derniers marchés enregistrés.
- `POST /companies` reçoit un profil JSON. Un exemple est fourni dans
  `shared/data/mock_company_profile.json`.
- `POST /tenders/{id}/documents` reçoit un fichier dans le champ multipart
  `file`. Les fichiers prêts après ingestion sont conservés dans le volume
  `p2_outputs` et leurs métadonnées sont rattachées au marché dans PostgreSQL.