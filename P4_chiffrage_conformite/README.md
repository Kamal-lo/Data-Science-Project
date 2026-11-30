# P4 — Chiffrage et Conformité

## Rôle
Je m'occupe des modules **D (Chiffrage)** et **E (Conformité)**, selon le plan du PDF
`repartition_equipe_projet_marches_publics.pdf`.

## Ce que je fais
- Paramètres réglementaires du Décret 2-22-431 (prix, seuils, délais)
- Modèle de prix de référence par région
- Alertes pour offres trop chères ou trop basses
- Check-list des documents obligatoires
- Vérification des dates et montants (caution)
- Tests sur d'anciens dossiers

## Dossiers
- `scripts/` — mon code
- `docs/` — documents de référence (règles du décret, etc.)
- `outputs/` — résultats (rapports, scénarios de prix)
- `tests/` — tests sur dossiers rejoués

## Tâches (voir le PDF pour les détails)

| Tâche | Statut | Fichier |
|---|---|---|
| T14 | Fait | `docs/T14-decret-2-22-431.md` |
| T50 | Fait | `scripts/reglementation_params.json`, `scripts/reglementation.py` |
| T51 | Fait | `scripts/prix_reference_model.py` |
| T52 | Fait | `scripts/bpu_comparator.py` |
| T53 | Fait | `scripts/price_optimizer.py` |
| T54 | Fait | `scripts/offer_alerts.py` |
| T55 | Fait | `scripts/compliance_checklist.py` |
| T56 | Fait | `scripts/document_checks.py` |
| T57 | Fait | `scripts/compliance_report.py` |
| T58 | Bloqué (attend T16 — design system de P5) | — |
| T59 | Fait | `tests/test_t59_rejeu.py` |
| T96 | Bloqué (attend T85 — validation de toute la chaîne) | — |
| T100 | Fait (brouillon) | `docs/T100-rapport-section-D-E.md` |

**Note sur les données :** T52, T55, T56, T57 et T59 ont été développés et testés avec les
données d'exemple du dossier `shared/dataset/` (5 DCE synthétiques + annotations), en
attendant que le pipeline réel du module B soit validé (Porte 2 / T37). Le format utilisé
pour T52 est déjà aligné sur le format réel de sortie de P2 (`table_extraction`, T27).