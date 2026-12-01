from sqlalchemy import column, insert, table
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.engine import Connection

from app.company_mapping import (
    bank_line_values,
    company_values,
    equipment_values,
    financial_values,
    personnel_values,
    qualification_values,
    reference_values,
    tender_preference_values,
)
from shared.schemas.company_profile_model import EntrepriseProfile


def _insert_rows(
    conn: Connection,
    table_name: str,
    rows: list[dict],
    *,
    json_columns: tuple[str, ...] = (),
) -> None:
    if not rows:
        return

    columns = [
        column(name, JSONB()) if name in json_columns else column(name)
        for name in rows[0]
    ]
    conn.execute(insert(table(table_name, *columns)), rows)


def insert_company(conn: Connection, profile: EntrepriseProfile) -> None:
    _insert_rows(conn, "companies", [company_values(profile)])
    _insert_rows(
        conn,
        "company_qualifications",
        qualification_values(profile),
        json_columns=("categories",),
    )
    _insert_rows(conn, "company_financials", financial_values(profile))
    _insert_rows(conn, "company_bank_lines", bank_line_values(profile))
    _insert_rows(
        conn,
        "company_personnel",
        personnel_values(profile),
        json_columns=("competences_cles",),
    )
    _insert_rows(conn, "company_equipment", equipment_values(profile))
    _insert_rows(
        conn,
        "company_references",
        reference_values(profile),
        json_columns=("mots_cles",),
    )
    _insert_rows(
        conn,
        "company_tender_preferences",
        [tender_preference_values(profile)],
        json_columns=(
            "domaines_cibles",
            "regions_cibles",
            "types_marches_exclus",
            "canaux_alertes",
        ),
    )