from shared.schemas.company_profile_model import EntrepriseProfile


def company_values(profile: EntrepriseProfile) -> dict:
    identity = profile.identification_administrative
    address = profile.coordonnees
    representative = profile.representant_legal

    return {
        "id": profile.id,
        "raison_sociale": identity.raison_sociale,
        "nom_commercial": identity.nom_commercial,
        "forme_juridique": identity.forme_juridique,
        "ice": identity.ice,
        "identifiant_fiscal": identity.identifiant_fiscal,
        "rc_numero": identity.registre_commerce.numero,
        "rc_tribunal_ville": identity.registre_commerce.tribunal_ville,
        "numero_patente": identity.numero_patente,
        "numero_affiliation_cnss": identity.numero_affiliation_cnss,
        "date_creation": identity.date_creation,
        "capital_social_mad": identity.capital_social_mad,
        "statut_pme": identity.statut_pme,
        "eligibilite_preference_nationale": identity.eligibilite_preference_nationale,
        "adresse_siege": address.adresse_siege,
        "complement_adresse": address.complement_adresse,
        "ville": address.ville,
        "code_postal": address.code_postal,
        "region": address.region,
        "telephone_fixe": address.telephone_fixe,
        "email_officiel": address.email_officiel,
        "site_web": str(address.site_web) if address.site_web else None,
        "rep_nom": representative.nom,
        "rep_prenom": representative.prenom,
        "rep_cin": representative.cin,
        "rep_nationalite": representative.nationalite,
        "rep_qualite": representative.qualite,
        "rep_pouvoir_signataire": representative.pouvoir_signataire,
        "rep_email": representative.email_notification,
        "rep_telephone": representative.telephone_mobile,
        "chiffre_affaires_moyen_3_ans_mad": (
            profile.capacites_financieres.chiffre_affaires_moyen_3_ans_mad
        ),
        "effectif_total_cnss": profile.moyens_humains.effectif_total_declare_cnss,
    }

def financial_values(profile: EntrepriseProfile) -> list[dict]:
    return [
        {
            "company_id": profile.id,
            "exercice_annee": bilan.exercice_annee,
            "chiffre_affaires_global_mad": bilan.chiffre_affaires_global_mad,
            "chiffre_affaires_secteur_mad": bilan.chiffre_affaires_secteur_mad,
            "resultat_net_mad": bilan.resultat_net_mad,
            "capitaux_propres_mad": bilan.capitaux_propres_mad,
            "tresorerie_nette_mad": bilan.tresorerie_nette_mad,
            "certifie_par_commissaire": bilan.certifie_par_commissaire_aux_comptes,
        }
        for bilan in profile.capacites_financieres.bilans_3_derniers_exercices
    ]


def bank_line_values(profile: EntrepriseProfile) -> list[dict]:
    return [
        {
            "company_id": profile.id,
            "banque_nom": ligne.banque,
            "agence": ligne.agence,
            "plafond_caution_mad": ligne.plafond_caution_mad,
            "encours_disponible_mad": ligne.encours_disponible_mad,
        }
        for ligne in profile.capacites_financieres.lignes_bancaires_caution
    ]
def personnel_values(profile: EntrepriseProfile) -> list[dict]:
    return [
        {
            "company_id": profile.id,
            "nom_complet": expert.nom_complet,
            "cin": expert.cin,
            "role_titre": expert.role_titre,
            "niveau_etudes": expert.niveau_etudes,
            "diplome": expert.diplome,
            "ecole_universite": expert.ecole_universite,
            "annees_experience_totale": expert.annees_experience_totale,
            "annees_experience_specifique": expert.annees_experience_specifique,
            "competences_cles": expert.competences_cles,
            "date_immatriculation_cnss": expert.date_immatriculation_cnss,
            "resume_cv": expert.resume_cv,
        }
        for expert in profile.moyens_humains.personnel_cle_experts
    ]


def equipment_values(profile: EntrepriseProfile) -> list[dict]:
    return [
        {
            "company_id": profile.id,
            "designation": item.designation,
            "categorie": item.categorie,
            "marque_modele": item.marque_modele,
            "immatriculation_ou_serie": item.immatriculation_ou_numero_serie,
            "annee_acquisition": item.annee_acquisition,
            "statut_possession": item.statut_possession,
            "etat_fonctionnel": item.etat_fonctionnel,
        }
        for item in profile.moyens_materiels.parc_materiel
    ]

def reference_values(profile: EntrepriseProfile) -> list[dict]:
    return [
        {
            "company_id": profile.id,
            "client_nom": reference.client_nom,
            "client_type": reference.client_type,
            "numero_marche": reference.numero_marche,
            "intitule_projet": reference.intitule_projet,
            "description_prestations": reference.description_prestations,
            "secteur_nomenclature": reference.secteur_nomenclature,
            "montant_marche_mad": reference.montant_marche_mad,
            "part_realisee_pct": reference.part_realisee_pourcentage,
            "annee_debut": reference.annee_debut,
            "annee_fin": reference.annee_fin,
            "attestation_bonne_fin_disponible": reference.attestation_bonne_fin_disponible,
            "signataire_attestation": reference.signataire_attestation,
            "mots_cles": reference.mots_cles_techniques,
        }
        for reference in profile.references_similaires
    ]


def tender_preference_values(profile: EntrepriseProfile) -> dict:
    preferences = profile.preferences_veille_et_strategie
    return {
        "company_id": profile.id,
        "domaines_cibles": preferences.domaines_cibles,
        "regions_cibles": preferences.regions_cibles,
        "types_marches_exclus": preferences.types_marches_exclus,
        "montant_min_souhaite_mad": preferences.montant_min_souhaite_mad,
        "montant_max_souhaite_mad": preferences.montant_max_souhaite_mad,
        "taux_marge_cible_pct": preferences.taux_marge_cible_pourcentage,
        "tolerance_risque": preferences.tolerance_risque_financier,
        "canaux_alertes": preferences.canaux_alertes,
    }

def qualification_values(profile: EntrepriseProfile) -> list[dict]:
    qualifications = profile.qualifications_et_certifications
    rows = []

    for certificate in qualifications.certificats_btp:
        rows.append({
            "company_id": profile.id,
            "type_qualification": "BTP_MINISTERE",
            "code_secteur_ou_domaine": certificate.secteur,
            "libelle": certificate.libelle_secteur,
            "classe": certificate.classe,
            "categories": certificate.categories,
            "numero_certificat": certificate.numero_certificat,
            "organisme_delivrance": None,
            "date_delivrance": certificate.date_delivrance,
            "date_expiration": certificate.date_expiration,
        })

    for approval in qualifications.agrements_etudes:
        rows.append({
            "company_id": profile.id,
            "type_qualification": "BUREAU_ETUDES",
            "code_secteur_ou_domaine": approval.domaine_code,
            "libelle": approval.domaine_libelle,
            "classe": None,
            "categories": [],
            "numero_certificat": approval.numero_agrement,
            "organisme_delivrance": None,
            "date_delivrance": None,
            "date_expiration": approval.date_expiration,
        })

    for certification in qualifications.certifications_normes:
        rows.append({
            "company_id": profile.id,
            "type_qualification": "CERTIFICATION_ISO",
            "code_secteur_ou_domaine": certification.norme,
            "libelle": certification.norme,
            "classe": None,
            "categories": [],
            "numero_certificat": certification.numero_certificat,
            "organisme_delivrance": certification.organisme_certificateur,
            "date_delivrance": None,
            "date_expiration": certification.date_expiration,
        })

    return rows