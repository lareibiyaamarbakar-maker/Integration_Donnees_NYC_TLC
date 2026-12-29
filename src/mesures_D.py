"""Section D : mesures pour D1, D2, D4 et D5. A lancer apres etape3_transformer.py.
Sorties : resultats/Partie_4_D/mesures_D.json et resultats/Partie_4_D/MESURES_D.md
Option --avec-transformation : relance aussi etape3 pour mesurer sa duree (quelques minutes)."""
from organisation_resultats import chemin_resultat
import csv, statistics, subprocess, sys, time
import polars as pl
import etape3_transformer as t3
from commun import BRUT, MOIS, RACINE, RESULTATS, TRAITE, connexion, ecrire, fichier

def chronometrer(f, essais=3):
    """Mediane de plusieurs essais, apres un premier passage non compte."""
    f()
    temps = []
    for _ in range(essais):
        t = time.perf_counter()
        resultat = f()
        temps.append(time.perf_counter() - t)
    return round(statistics.median(temps), 3), resultat

def taille_mo(dossier):
    return round(sum(p.stat().st_size for p in dossier.rglob("*.parquet")) / 1e6, 1)

res = {}
if "--avec-transformation" in sys.argv:
    t = time.perf_counter()
    subprocess.run([sys.executable, str(RACINE / "src/etape3_transformer.py")], check=True)
    res["D2_duree_transformation_s"] = round(time.perf_counter() - t, 1)

con = connexion()
# Architecture materialisee : la table deja transformee
con.execute(f"""CREATE VIEW materialisee AS SELECT * FROM read_parquet(
    '{TRAITE}/fait_course/**/*.parquet', hive_partitioning=true)""")
# Architecture virtualisee : mapping et regles recalcules a chaque question, sur les fichiers bruts.
# Le controle des doublons n'y est pas rejoue : les comptes sont compares ci-dessous.
union = " UNION ALL ".join([t3.lire_yellow(con, m) for m in MOIS] + [t3.lire_hvfhv(con, m) for m in MOIS])
con.execute(f"""CREATE VIEW virtualisee AS SELECT * FROM ({union})
    WHERE total_facture >= 0 AND arrivee_a >= depart_a AND strftime(depart_a, '%Y-%m') = mois_source""")
QUESTIONS = {
    "Q1_volumes": "SELECT categorie, annee, count(*) FROM {t} GROUP BY ALL ORDER BY ALL",
    "Q3_departs": """SELECT categorie, annee, zone_depart, count(*) FROM {t}
        WHERE zone_depart BETWEEN 1 AND 263 GROUP BY ALL ORDER BY ALL""",
    "Q5_prix_mile": """SELECT categorie, annee, round(median(montant_hors_pourboire / distance_miles), 4)
        FROM {t} WHERE distance_miles > 0 AND distance_miles <= 200 AND tarif_base > 0
        GROUP BY ALL ORDER BY ALL"""}
res["D1_materialisee_virtualisee"] = []
for nom, sql in QUESTIONS.items():
    a, ra = chronometrer(lambda: con.execute(sql.format(t="materialisee")).fetchall())
    b, rb = chronometrer(lambda: con.execute(sql.format(t="virtualisee")).fetchall())
    # Comparaison en texte : l'annee peut etre lue comme texte ou comme nombre selon la vue
    egal = [tuple(map(str, l)) for l in ra] == [tuple(map(str, l)) for l in rb]
    res["D1_materialisee_virtualisee"].append(dict(question=nom, materialisee_s=a, virtualisee_s=b,
        rapport=round(b / a, 1) if a else None, resultats_identiques=egal))

# DuckDB contre Polars : meme requete sur les fichiers HVFHV bruts
chemins = [fichier("fhvhv", m).as_posix() for m in MOIS]
liste = ", ".join(f"'{c}'" for c in chemins)
d, rd = chronometrer(lambda: con.execute(f"""SELECT PULocationID, count(*), median(trip_time)
    FROM read_parquet([{liste}], union_by_name=true) WHERE trip_time > 0
    GROUP BY ALL ORDER BY PULocationID""").fetchall())
p, rp = chronometrer(lambda: pl.concat([pl.scan_parquet(c).select("PULocationID", "trip_time") for c in chemins])
    .filter(pl.col("trip_time") > 0).group_by("PULocationID")
    .agg(pl.len().alias("n"), pl.col("trip_time").median().alias("t")).sort("PULocationID").collect().rows())
res["D1_duckdb_polars"] = dict(duckdb_s=d, polars_s=p,
    resultats_identiques=[tuple(map(float, l)) for l in rd] == [tuple(map(float, l)) for l in rp])
res["D4_stockage"] = dict(brut_mo=taille_mo(BRUT), traite_mo=taille_mo(TRAITE),
    memoire_max=con.execute("SELECT current_setting('memory_limit')").fetchone()[0])

# D5 : lignage d'une course reelle a duree nulle, choisie de facon stable (plus petit identifiant)
def ligne(sql):
    c = con.execute(sql)
    return dict(zip([x[0] for x in c.description], c.fetchone() or []))

m = MOIS[1]
v = ligne(f"""SELECT * FROM materialisee WHERE categorie = 'yellow' AND annee = {m[:4]}
    AND arrivee_a = depart_a AND distance_miles > 0 AND confiance_zone = 'eleve'
    ORDER BY id_course LIMIT 1""")
if v:
    source = ligne(f"""SELECT VendorID, tpep_pickup_datetime, tpep_dropoff_datetime, PULocationID, DOLocationID,
        trip_distance, fare_amount, tip_amount, total_amount, payment_type FROM read_parquet('{fichier('yellow', m)}')
        WHERE CAST(VendorID AS VARCHAR) = '{v['operateur']}' AND tpep_pickup_datetime = TIMESTAMP '{v['depart_a']}'
          AND tpep_dropoff_datetime = TIMESTAMP '{v['arrivee_a']}' AND PULocationID = {v['zone_depart']}
          AND DOLocationID = {v['zone_arrivee']} AND trip_distance = {v['distance_miles']}
          AND total_amount = {v['total_facture']}""")
    nom = fichier("yellow", m).name
    with open(RACINE / "docs/sources.csv", encoding="utf-8") as f:
        origine = next((l for l in csv.DictReader(f) if l["fichier"] == nom), {})
    res["D5_lignage"] = dict(
        fichier=nom, url=origine.get("url"), sha256=origine.get("sha256"), telecharge_le=origine.get("date"),
        valeurs_brutes=source,
        valeurs_integrees={k: v[k] for k in ("id_course", "categorie", "annee", "operateur", "depart_a",
            "distance_miles", "montant_hors_pourboire", "duree_min", "duree_fiable", "confiance_zone",
            "paire_opposee", "vers_zone_peage")})

ecrire("mesures_D.json", res)
md = ["# Mesures de la section D", ""]
for cle, val in res.items():
    md += [f"## {cle}", ""]
    if isinstance(val, list):
        md += ["| " + " | ".join(val[0]) + " |", "|" + "---|" * len(val[0]),
               *("| " + " | ".join(str(x) for x in l.values()) + " |" for l in val)]
    elif isinstance(val, dict):
        for k, x in val.items():
            md += [f"- {k} :", *(f"  - {a} : {b}" for a, b in x.items())] if isinstance(x, dict) else [f"- {k} : {x}"]
    else:
        md.append(str(val))
    md.append("")
(chemin_resultat(RESULTATS, 'MESURES_D.md')).write_text("\n".join(md), encoding="utf-8")
print("\n".join(md))
