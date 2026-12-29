"""Organisation unique des sorties A–G, sans dépendance tierce."""
import os
from pathlib import Path

RACINE = Path(__file__).resolve().parents[1]
PARTIES = {lettre: f"Partie_{i}_{lettre}" for i, lettre in enumerate("ABCDEFG", 1)}
NOMS = {
    "A": ("sources.csv", "controle_MTA.json"),
    "B": ("audit.json", "complements_B.json", "impact_b8.json", "sensibilite.csv",
          "matrice_B8.csv", "paires_volumes.csv", "paires_paiements.csv", "verification_paires.json"),
    "C": ("bilan_regles.json", "mesures_C.json", "MESURES_C.md"),
    "D": ("mesures_D.json", "MESURES_D.md"),
    "E": ("empreinte_E1.json", "E3_bilan.csv", "E3_signales.csv", "qualite.json",
          "qualite_avant_apres.csv", "analyses.json", "E6_comparaison_TLC.csv",
          "E6_comparaison_TLC.json", "validation_conformite.json",
          "Q1_volumes.csv", "Q2_heures.csv", "Q3_top_zones.csv", "Q4_duree.csv",
          "Q5_prix_mile.csv", "Q6_peage.csv"),
    "F": ("F_modele.json", "modeles_ia.pkl", "F_predictions.csv", "F_evaluation.json",
          "F_erreurs.csv", "F_erreurs_injection.csv"),
    "G": ("G2_global.csv", "vie_privee.csv", "vie_privee.json", "G3_publication.csv"),
}
INDEX = {nom: p for p, noms in NOMS.items() for nom in noms}
ETAPES = {
    "etape1_telecharger": "A", "verifier_mta": "A",
    "etape2_auditer": "B", "etape2b_impact": "B", "etape2c_complements_B": "B",
    "complement_AB": "B", "matrice_B8": "B", "verif_paires": "B",
    "etape3_transformer": "C", "mesures_C": "C", "mesures_D": "D",
    "etape4_qualite": "E", "etape5_analyser": "E", "etape6_comparer_tlc": "E",
    "empreinte": "E", "etape7_ia": "F", "evaluer_ia": "F", "etape8_vie_privee": "G",
}
HISTORIQUES = {
    "CD_rejoue": "D", "MTA_rejoue": "A", "audit_rejoue": "B", "complements": "B",
    "dependances": "E", "empreinte_finale": "E", "ia": "F", "ia_rejoue": "F",
    "ingestion": "A", "plan_lanceur": "E", "repro": "E", "tests": "E",
    "transformation": "C", "validation": "E",
}

def racine_resultats():
    p = Path(os.environ.get("TLC_RESULTATS", RACINE / "resultats"))
    return p if p.is_absolute() else RACINE / p

def partie(racine, lettre):
    return Path(racine) / PARTIES[lettre]

def chemin_resultat(racine, nom, *, creer=True):
    """Résout un nom de résultat connu, y compris les figures."""
    if nom.endswith(".png"):
        lettre = "G" if nom == "G2_risque.png" else "E"
        p = partie(racine, lettre) / "figures" / nom
    else:
        p = partie(racine, INDEX[nom]) / nom
    if creer:
        p.parent.mkdir(parents=True, exist_ok=True)
    return p

def chemin_log(racine, nom, dossier="execution_pipeline"):
    lettre = ETAPES.get(nom, HISTORIQUES.get(nom, "E"))
    return partie(racine, lettre) / dossier / f"{nom}.log"

def chemin_journal(racine, dossier="execution_pipeline"):
    return partie(racine, "E") / dossier / "journal.json"

def racine_reproductibilite(racine):
    return partie(racine, "E") / "reproductibilite"

def destination_ancienne(rel):
    """Correspondance exacte de l'ancienne arborescence vers la nouvelle."""
    rel = Path(rel)
    parts = rel.parts
    if len(parts)==1:
        return chemin_resultat(Path(), parts[0], creer=False)
    if parts[0]=="figures":
        return chemin_resultat(Path(), parts[1], creer=False)
    if parts[0] in ("execution","execution_pipeline","execution_ia"):
        dossier = "execution_historique" if parts[0]=="execution" else parts[0]
        if parts[1]=="journal.json":
            return chemin_journal(Path(), dossier)
        return chemin_log(Path(), Path(parts[1]).stem, dossier)
    if parts[0] in ("CD_rejoue","MTA_rejoue","audit_rejoue"):
        return partie(Path(), INDEX[parts[1]]) / "rejoue" / parts[1]
    if parts[0]=="reproductibilite":
        base=racine_reproductibilite(Path())
        if parts[1]=="comparaison.json": return base / parts[1]
        suite = parts[2:]
        if suite[0]=="execution": suite=("execution_pipeline", *suite[1:])
        return base / parts[1] / destination_ancienne(Path(*suite))
    raise ValueError(f"Chemin historique non classé : {rel}")
