"""Etape 1 : telecharger les 5 fichiers, les verifier et noter leur origine."""
import csv, datetime, hashlib, sys, urllib.error, urllib.request
import pyarrow.parquet as pq
from commun import BRUT, CFG, MOIS, RACINE, RESULTATS
from organisation_resultats import chemin_resultat

def sources():
    for cat in ("yellow", "fhvhv"):
        for mois in MOIS:
            nom = f"{cat}_tripdata_{mois}.parquet"
            yield nom, f"{CFG['url_base']}/trip-data/{nom}"
    yield "taxi_zone_lookup.csv", f"{CFG['url_base']}/misc/taxi_zone_lookup.csv"

def telecharger(url, cible):
    temporaire = cible.with_suffix(".part")
    with urllib.request.urlopen(url, timeout=60) as rep, open(temporaire, "wb") as f:
        while bloc := rep.read(1 << 20):
            f.write(bloc)
    temporaire.replace(cible)          # jamais de fichier a moitie telecharge

def main():
    BRUT.mkdir(parents=True, exist_ok=True)
    journal = []
    for nom, url in sources():
        cible = BRUT / nom
        try:
            if not cible.exists():
                print("Telechargement", nom)
                telecharger(url, cible)
            lignes = (pq.ParquetFile(cible).metadata.num_rows if nom.endswith("parquet")
                      else sum(1 for _ in open(cible, encoding="utf-8")) - 1)
        except (urllib.error.URLError, OSError) as e:
            sys.exit(f"ECHEC pour {nom}\n  URL : {url}\n  Cause : {e}\n"
                     "  Verifiez l'URL sur la page officielle TLC puis config/config.yaml.")
        except Exception as e:
            sys.exit(f"ECHEC : {nom} n'est pas au format attendu ({e}).")
        empreinte = hashlib.sha256()
        with open(cible, "rb") as f:
            while bloc := f.read(1 << 20):
                empreinte.update(bloc)
        journal.append([nom, url, cible.stat().st_size, lignes, empreinte.hexdigest(),
                        datetime.date.today().isoformat()])
        print(f"OK {nom} : {lignes:,} lignes")
    for destination in (RACINE / "docs/sources.csv", chemin_resultat(RESULTATS,"sources.csv")):
        with open(destination, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(
                [["fichier", "url", "octets", "lignes", "sha256", "date"], *journal])

if __name__ == "__main__":
    main()
