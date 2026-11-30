"""T52 - Verifie le remplissage assiste du BPU et la comparaison aux prix
de reference, sur des cas construits pour declencher chaque type d'alerte."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from bpu_comparator import comparer_bpu_extrait, parser_nombre_fr, charger_corpus_historique_bpu


def test_parser_nombre_fr():
    assert parser_nombre_fr("1 000,50") == 1000.50
    assert parser_nombre_fr("250,00") == 250.0
    assert parser_nombre_fr(None) is None
    assert parser_nombre_fr("abc") is None


def test_corpus_charge_sans_erreur():
    """Les 5 BPU du jeu partage ont des noms de colonnes differents
    (designation_prestation / designation_des_ouvrages / designation_equipement) :
    le chargement du corpus doit gerer les trois cas sans planter."""
    corpus = charger_corpus_historique_bpu()
    assert len(corpus) > 0
    assert all("designation" in poste and "prix_unitaire_ht_mad" in poste for poste in corpus)


def test_incoherence_arithmetique_detectee():
    tables = [{
        "classification": "bpu",
        "price_lines": [{
            "fields": {
                "designation": {"value": "Poste quelconque"},
                "unit": {"value": "m2"},
                "quantity": {"value": "100"},
                "unit_price": {"value": "50,00"},
                "amount": {"value": "4 000,00"},  # devrait etre 5000
            },
            "missing_fields": [],
        }],
    }]
    resultat = comparer_bpu_extrait(tables)
    assert resultat["nombre_alertes"] >= 1
    assert any("Incoherence arithmetique" in a for a in resultat["lignes"][0]["alertes"])


def test_prix_unitaire_coherent_ne_declenche_pas_fausse_alerte():
    """Un prix proche de l'historique reel (beton arme en fondations,
    ~1400-1650 MAD/m3) ne doit pas etre signale a tort."""
    tables = [{
        "classification": "bpu",
        "price_lines": [{
            "fields": {
                "designation": {"value": "Beton arme en fondations semelles et longrines"},
                "unit": {"value": "m3"},
                "quantity": {"value": "100"},
                "unit_price": {"value": "1500,00"},
                "amount": {"value": "150000,00"},
            },
            "missing_fields": [],
        }],
    }]
    resultat = comparer_bpu_extrait(tables)
    assert resultat["lignes"][0]["alertes"] == []


def test_classification_non_bpu_ignoree():
    """Une table classee 'ordinary' (pas un BPU) ne doit pas etre traitee."""
    tables = [{"classification": "ordinary", "price_lines": [{"fields": {}}]}]
    resultat = comparer_bpu_extrait(tables)
    assert resultat["lignes"] == []
    assert resultat["montant_total_recalcule_mad"] == 0.0


if __name__ == "__main__":
    test_parser_nombre_fr()
    test_corpus_charge_sans_erreur()
    test_incoherence_arithmetique_detectee()
    test_prix_unitaire_coherent_ne_declenche_pas_fausse_alerte()
    test_classification_non_bpu_ignoree()
    print("Tous les tests T52 sont passes.")
