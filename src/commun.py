"""Fonctions partagees : configuration, connexion DuckDB, lecture des sources."""
import json, os
from pathlib import Path
import duckdb, yaml
from organisation_resultats import chemin_resultat, racine_resultats

RACINE = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((RACINE / "config/config.yaml").read_text(encoding="utf-8"))
BRUT = Path(os.environ.get("TLC_BRUT", RACINE / "data/raw"))
TRAITE = Path(os.environ.get("TLC_TRAITE", RACINE / "data/processed"))
RESULTATS = racine_resultats()
MOIS = CFG["mois"]
S = CFG["seuils"]

def fichier(categorie, mois):
    return BRUT / f"{categorie}_tripdata_{mois}.parquet"

def connexion():
    (TRAITE / "tmp").mkdir(parents=True, exist_ok=True)   # debordement sur disque si memoire pleine
    con = duckdb.connect()
    con.execute("SET threads=3")
    con.execute("SET preserve_insertion_order=false")
    con.execute(f"SET memory_limit='{CFG['duckdb']['memoire']}'")
    con.execute(f"SET temp_directory='{TRAITE / 'tmp'}'")
    con.execute(f"CREATE VIEW zones AS SELECT * FROM read_csv('{BRUT / 'taxi_zone_lookup.csv'}')")
    con.execute(f"CREATE VIEW zones_peage AS SELECT * FROM read_csv('{RACINE / 'docs/zones_peage.csv'}')")
    return con

def colonnes(con, chemin):
    """Nom -> type, en minuscules (Airport_fee et airport_fee deviennent identiques)."""
    lignes = con.execute(f"DESCRIBE SELECT * FROM read_parquet('{chemin}')").fetchall()
    return {l[0].lower(): l[1] for l in lignes}

def ecrire(nom, objet):
    RESULTATS.mkdir(parents=True, exist_ok=True)
    texte = json.dumps(objet, indent=2, ensure_ascii=False, default=str)
    chemin_resultat(RESULTATS, nom).write_text(texte, encoding="utf-8")
