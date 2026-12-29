"""Vues et conventions partagées E–G."""
from commun import *
from etape3_transformer import lire_yellow, lire_hvfhv

def vues(brut=True):
    c=connexion()
    if brut:
        union=" UNION ALL ".join(fn(c,m) for fn in (lire_yellow,lire_hvfhv) for m in MOIS)
        c.execute(f"CREATE VIEW brut AS SELECT *, date_diff('second',depart_a,arrivee_a) duree_s FROM ({union})")
    c.execute(f"CREATE VIEW fait AS SELECT * FROM read_parquet('{TRAITE}/fait_course/**/*.parquet',hive_partitioning=true)")
    c.execute(f"CREATE VIEW dim_zone AS SELECT * FROM read_parquet('{TRAITE}/dim_zone.parquet')")
    return c

def export(c,nom,sql):
    RESULTATS.mkdir(parents=True,exist_ok=True)
    df=c.execute(sql).fetchdf()
    df.to_csv(chemin_resultat(RESULTATS, f"{nom}.csv"),index=False)
    return df

CLE="categorie,operateur,depart_a,arrivee_a,zone_depart,zone_arrivee,distance_miles,montant_hors_pourboire"
