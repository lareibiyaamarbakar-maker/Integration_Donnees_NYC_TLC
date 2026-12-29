"""Lanceur unique du projet NYC TLC : pipeline A–G, audit A/B et reproductibilité."""
import argparse
import csv
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

from src.organisation_resultats import (
    chemin_resultat, chemin_log, chemin_journal,
    racine_resultats, racine_reproductibilite,
)

R = Path(__file__).resolve().parent
AUDIT = [
    "etape1_telecharger", "etape2_auditer", "etape2b_impact",
    "etape2c_complements_B", "complement_AB", "matrice_B8",
]
PAIRES = ["etape3_transformer", "verif_paires"]
MTA = "verifier_mta"
RESEAU = {"etape1_telecharger", MTA}
MESURES = ["mesures_C", "mesures_D"]
PIPELINE = [
    "etape4_qualite", "etape5_analyser", "etape6_comparer_tlc",
    "etape8_vie_privee", "empreinte",
]
IA = ["etape7_ia", "evaluer_ia"]


def mta_deja_verifie():
    """Vérifie que le contrôle MTA sauvegardé correspond aux 38 zones locales."""
    path = chemin_resultat(racine_resultats(), "controle_MTA.json", creer=False)
    with path.open(encoding="utf-8") as f:
        controle = json.load(f)
    with (R / "docs" / "zones_peage.csv").open(encoding="utf-8") as f:
        local = {int(r["LocationID"]) for r in csv.DictReader(f)}
    if len(local) != 38 or set(controle["officiel"]) != local or controle.get("ecart") != []:
        raise ValueError("Le contrôle MTA ne correspond pas aux 38 zones locales.")


def commande(nom):
    """Utilise truststore si disponible pour les scripts réseau, sans désactiver TLS."""
    script = R / "src" / f"{nom}.py"
    if nom in RESEAU and importlib.util.find_spec("truststore") is not None:
        code = (
            "import sys, runpy, truststore; truststore.inject_into_ssl(); "
            "sys.path.insert(0, sys.argv[1]); "
            "runpy.run_path(sys.argv[2], run_name='__main__')"
        )
        return [sys.executable, "-c", code, str(script.parent), str(script)]
    return [sys.executable, str(script)]


def executer(noms, env, sortie, dossier):
    """Exécute les scripts dans l'ordre et conserve leurs logs et durées."""
    journal = []
    for nom in noms:
        debut = time.perf_counter()
        print(nom, flush=True)
        log = chemin_log(sortie, nom, dossier)
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("w", encoding="utf-8") as f:
            resultat = subprocess.run(
                commande(nom), cwd=R, env=env, stdout=f, stderr=subprocess.STDOUT,
            )
        journal.append({
            "etape": nom,
            "secondes": round(time.perf_counter() - debut, 3),
            "code": resultat.returncode,
        })
        jp = chemin_journal(sortie, dossier)
        jp.parent.mkdir(parents=True, exist_ok=True)
        jp.write_text(json.dumps({
            "python": platform.python_version(),
            "systeme": platform.platform(),
            "etapes": journal,
        }, indent=2, ensure_ascii=False), encoding="utf-8")
        if resultat.returncode:
            raise SystemExit(f"Échec {nom}, voir {log}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--ab", "--audit-ab", action="store_true",
                      help="Exécute la contribution A/B, ancien run_ab.py.")
    mode.add_argument("--paires-seules", action="store_true",
                      help="Reconstruit le fait course et vérifie les paires opposées.")
    p.add_argument("--audit-complet", action="store_true",
                   help="Inclut tous les diagnostics A/B et les mesures C/D.")
    p.add_argument("--reproductibilite", action="store_true",
                   help="Deux exécutions indépendantes du pipeline E/G.")
    p.add_argument("--sans-ia", action="store_true", help="Exclut les scripts de la partie F.")
    p.add_argument("--plan", action="store_true", help="Affiche les étapes sans les exécuter.")
    p.add_argument("--reutiliser-mta", action="store_true",
                   help="Réutilise un contrôle MTA local après validation.")
    a = p.parse_args()

    if (a.ab or a.paires_seules) and (a.audit_complet or a.reproductibilite):
        p.error("--audit-complet et --reproductibilite concernent le pipeline complet.")
    if a.paires_seules and a.reutiliser_mta:
        p.error("--reutiliser-mta ne concerne pas --paires-seules.")

    controle = [] if a.reutiliser_mta else [MTA]
    ia = []
    if a.paires_seules:
        core = PAIRES
        dossier = "execution_paires"
    elif a.ab:
        core = AUDIT + controle + PAIRES
        dossier = "execution_ab"
    else:
        audit = AUDIT if a.audit_complet else AUDIT[:2]
        core = audit[:1] + controle + audit[1:] + PAIRES
        if a.audit_complet:
            core += MESURES
        core += PIPELINE
        ia = [] if a.sans_ia else IA
        dossier = "execution_pipeline"

    noms = core + ia
    manquants = [nom for nom in noms if not (R / "src" / f"{nom}.py").is_file()]
    if a.plan:
        for nom in noms:
            print(nom + (" [manquant]" if nom in manquants else ""))
        return
    if manquants:
        p.exit(1, "Scripts manquants : " + ", ".join(manquants) + "\n")
    if a.reutiliser_mta:
        try:
            mta_deja_verifie()
        except (OSError, ValueError, KeyError, TypeError) as e:
            p.exit(1, f"Réutilisation MTA impossible : {e}\nRelancer sans --reutiliser-mta.\n")

    env = os.environ.copy()
    sortie = racine_resultats()
    if a.reproductibilite:
        root = racine_reproductibilite(sortie)
        sig = []
        for i in (1, 2):
            out = root / f"run{i}"
            ep = dict(env, TLC_TRAITE=str(R / "data" / f"repro{i}"),
                      TLC_RESULTATS=str(out))
            executer(core, ep, out, dossier)
            sig.append(json.loads(chemin_resultat(out, "empreinte_E1.json").read_text(encoding="utf-8")))
        (root / "comparaison.json").write_text(json.dumps({
            "identique": sig[0] == sig[1], "run1": sig[0], "run2": sig[1],
        }, indent=2), encoding="utf-8")
        if sig[0] != sig[1]:
            raise SystemExit("Signatures différentes")
        if ia:
            executer(ia, env, sortie, "execution_ia")
    else:
        executer(noms, env, sortie, dossier)
    print("Exécution terminée. Résultats :", sortie, flush=True)


if __name__ == "__main__":
    main()
