"""T52 - Remplissage assiste du BPU et comparaison aux prix de reference.

Consomme le format de sortie de table_extraction (P2, T27) : une liste de
tables avec 'classification' et 'price_lines', chaque ligne ayant des
'fields' (price_number, designation, unit, quantity, unit_price, amount),
chacun sous la forme {"value": "..."} en notation francaise (virgule
decimale, espace comme separateur de milliers).
"""

import csv
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

SHARED_DCE_DIR = Path(__file__).parent.parent.parent / "shared" / "dataset" / "dce"


def normaliser(texte):
    """Retourne l'ensemble des mots significatifs d'un texte, sans accents
    ni ponctuation, pour permettre une comparaison approximative."""
    texte = unicodedata.normalize("NFKD", texte or "")
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    texte = texte.lower()
    texte = re.sub(r"[^\w\s]", " ", texte)
    return set(texte.split())


def parser_nombre_fr(valeur):
    """Convertit un nombre au format francais ('1 000,50') en float."""
    if valeur is None:
        return None
    valeur = str(valeur).replace(" ", "").replace("\xa0", "").replace(",", ".")
    try:
        return float(valeur)
    except ValueError:
        return None


COLONNES_DESIGNATION_POSSIBLES = [
    "designation_des_ouvrages",
    "designation_prestation",
    "designation_equipement",
]


def charger_corpus_historique_bpu():
    """Rassemble tous les postes de prix des BPU historiques (jeu de donnees
    partage) pour servir de reference au remplissage assiste. Le nom de la
    colonne de designation varie selon le type de marche (travaux, services,
    fournitures), on essaie donc plusieurs noms possibles."""
    corpus = []
    for bpu_file in SHARED_DCE_DIR.glob("*/BPU_Bordereau_Prix.csv"):
        with open(bpu_file, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                colonne_designation = next(
                    (c for c in COLONNES_DESIGNATION_POSSIBLES if c in row), None
                )
                if colonne_designation is None:
                    continue
                try:
                    prix_unitaire = float(row["prix_unitaire_ht_mad"])
                except (KeyError, ValueError):
                    continue
                designation = row[colonne_designation]
                corpus.append({
                    "designation": designation,
                    "unite": row.get("unite", ""),
                    "prix_unitaire_ht_mad": prix_unitaire,
                    "mots": normaliser(designation),
                })
    return corpus


def suggerer_prix_unitaire(designation, corpus, unite=None, top_n=3, seuil_similarite=0.25):
    """Cherche les postes historiques les plus proches (similarite de mots,
    indice de Jaccard) et renvoie une fourchette de prix suggeree.

    Deux garde-fous evitent les faux rapprochements : un seuil minimal de
    similarite (seuil_similarite), et, quand l'unite est connue, on ne
    compare qu'a des postes de la meme unite (un m3 ne doit pas etre compare
    a un forfait)."""
    mots_cible = normaliser(designation)
    scores = []
    for poste in corpus:
        if unite and poste["unite"] and poste["unite"].strip().lower() != unite.strip().lower():
            continue
        intersection = mots_cible & poste["mots"]
        union = mots_cible | poste["mots"]
        similarite = len(intersection) / len(union) if union else 0
        if similarite >= seuil_similarite:
            scores.append((similarite, poste))

    scores.sort(key=lambda x: x[0], reverse=True)
    meilleurs = [p for _, p in scores[:top_n]]

    if not meilleurs:
        return None

    prix = [p["prix_unitaire_ht_mad"] for p in meilleurs]
    return {
        "prix_suggere_min": min(prix),
        "prix_suggere_max": max(prix),
        "prix_suggere_moyen": sum(prix) / len(prix),
        "postes_references": [p["designation"] for p in meilleurs],
    }


def comparer_bpu_extrait(tables_extraites, corpus=None, seuil_ecart_pct=30):
    """Prend la sortie de table_extraction (P2, T27), reverifie
    l'arithmetique de chaque ligne (independamment de T27), et compare
    chaque prix unitaire extrait aux prix historiques similaires."""
    if corpus is None:
        corpus = charger_corpus_historique_bpu()

    resultats = []
    montant_total_recalcule = 0.0

    for table in tables_extraites:
        if table.get("classification") not in ("bpu", "bpu_candidate"):
            continue
        for ligne in table.get("price_lines", []):
            champs = ligne.get("fields", {})
            designation = champs.get("designation", {}).get("value")
            unite = champs.get("unit", {}).get("value")
            quantite = parser_nombre_fr(champs.get("quantity", {}).get("value"))
            prix_unitaire = parser_nombre_fr(champs.get("unit_price", {}).get("value"))
            montant_declare = parser_nombre_fr(champs.get("amount", {}).get("value"))

            alertes = []

            if quantite is not None and prix_unitaire is not None:
                montant_recalcule = round(quantite * prix_unitaire, 2)
                montant_total_recalcule += montant_recalcule
                if montant_declare is not None and abs(montant_recalcule - montant_declare) > 1:
                    alertes.append(
                        f"Incoherence arithmetique : quantite x prix unitaire = "
                        f"{montant_recalcule:,.2f} MAD mais montant declare = "
                        f"{montant_declare:,.2f} MAD"
                    )

            suggestion = suggerer_prix_unitaire(designation, corpus, unite=unite) if designation else None
            if suggestion and prix_unitaire is not None and suggestion["prix_suggere_moyen"]:
                ecart_pct = (
                    (prix_unitaire - suggestion["prix_suggere_moyen"])
                    / suggestion["prix_suggere_moyen"] * 100
                )
                if abs(ecart_pct) > seuil_ecart_pct:
                    alertes.append(
                        f"Prix unitaire ({prix_unitaire:,.2f} MAD) s'ecarte de {ecart_pct:+.0f}% "
                        f"du prix historique moyen pour des postes similaires "
                        f"({suggestion['prix_suggere_moyen']:,.2f} MAD)"
                    )

            resultats.append({
                "designation": designation,
                "quantite": quantite,
                "prix_unitaire_extrait": prix_unitaire,
                "montant_declare": montant_declare,
                "suggestion_historique": suggestion,
                "alertes": alertes,
            })

    return {
        "lignes": resultats,
        "montant_total_recalcule_mad": round(montant_total_recalcule, 2),
        "nombre_alertes": sum(len(r["alertes"]) for r in resultats),
    }


if __name__ == "__main__":
    # Exemple de tables extraites au format P2/T27, avec un prix suspect et
    # une incoherence arithmetique volontaires, pour verifier les alertes.
    tables_exemple = [
        {
            "classification": "bpu",
            "price_lines": [
                {
                    "fields": {
                        "designation": {"value": "Beton arme en fondations semelles et longrines"},
                        "unit": {"value": "m3"},
                        "quantity": {"value": "650"},
                        "unit_price": {"value": "1400,00"},
                        "amount": {"value": "910 000,00"},
                    },
                    "missing_fields": [],
                },
                {
                    "fields": {
                        "designation": {"value": "Terrassements generaux en deblais et remblais"},
                        "unit": {"value": "m3"},
                        "quantity": {"value": "4500"},
                        "unit_price": {"value": "250,00"},  # anormalement eleve (historique ~65 MAD)
                        "amount": {"value": "1 125 000,00"},
                    },
                    "missing_fields": [],
                },
                {
                    "fields": {
                        "designation": {"value": "Plancher en corps creux"},
                        "unit": {"value": "m2"},
                        "quantity": {"value": "3800"},
                        "unit_price": {"value": "280,00"},
                        "amount": {"value": "1 000 000,00"},  # incoherent (devrait etre 1 064 000)
                    },
                    "missing_fields": [],
                },
            ],
        }
    ]

    resultat = comparer_bpu_extrait(tables_exemple)

    print(f"Montant total recalcule : {resultat['montant_total_recalcule_mad']:,.2f} MAD")
    print(f"Nombre d'alertes : {resultat['nombre_alertes']}\n")

    for ligne in resultat["lignes"]:
        print(f"- {ligne['designation']}")
        print(f"    quantite={ligne['quantite']}  prix_unitaire={ligne['prix_unitaire_extrait']}")
        if ligne["suggestion_historique"]:
            s = ligne["suggestion_historique"]
            print(
                f"    Reference historique : {s['prix_suggere_min']:.2f} - {s['prix_suggere_max']:.2f} MAD "
                f"(moyenne {s['prix_suggere_moyen']:.2f})"
            )
        for a in ligne["alertes"]:
            print(f"    ! {a}")
        print()
