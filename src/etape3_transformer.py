"""Etape 3 : mapping (C2), harmonisation (C3), regles (C4), variables derivees (C5)."""
import shutil
from commun import MOIS, S, TRAITE, colonnes, connexion, ecrire, fichier

def col(cols, nom, defaut="0"):
    """Champ s'il existe dans ce fichier, sinon valeur par defaut (ex. peage avant 2025)."""
    return f"coalesce({nom}, 0)" if nom in cols else defaut

def lire_yellow(con, mois):
    c = colonnes(con, fichier("yellow", mois))
    surcharges = f"{col(c,'congestion_surcharge')} + {col(c,'airport_fee')} + {col(c,'cbd_congestion_fee')}"
    base = "fare_amount + extra + mta_tax + tip_amount + tolls_amount + improvement_surcharge"
    ecart = f"total_amount - ({base} + {surcharges})"
    t = S["tolerance_tarif"]
    return f"""
      SELECT 'yellow' AS categorie, {mois[:4]} AS annee, '{mois}' AS mois_source,
        CAST(VendorID AS VARCHAR) AS operateur,
        tpep_pickup_datetime AS depart_a, tpep_dropoff_datetime AS arrivee_a,
        PULocationID AS zone_depart, DOLocationID AS zone_arrivee,
        trip_distance AS distance_miles, fare_amount AS tarif_base,
        total_amount AS total_facture,
        total_amount - coalesce(tip_amount, 0) AS montant_hors_pourboire,
        {col(c,'cbd_congestion_fee')} AS peage_urbain, payment_type AS mode_paiement,
        CASE WHEN abs({ecart}) <= {t} THEN 'exact'
             WHEN VendorID = 1 AND abs({ecart} + {surcharges}) <= {t} THEN 'surcharge_dans_extra'
             WHEN congestion_surcharge IS NULL AND abs({ecart} - 2.5) <= {t} THEN 'surcharge_absente'
             ELSE 'incoherent' END AS controle_tarif
      FROM read_parquet('{fichier("yellow", mois)}')"""

def lire_hvfhv(con, mois):
    c = colonnes(con, fichier("fhvhv", mois))
    parts = ["tolls", "bcf", "sales_tax", "congestion_surcharge", "airport_fee", "cbd_congestion_fee"]
    somme = " + ".join(col(c, p) for p in parts)
    positives = " AND ".join(f"{col(c, p)} >= 0" for p in parts)
    return f"""
      SELECT 'hvfhv' AS categorie, {mois[:4]} AS annee, '{mois}' AS mois_source,
        hvfhs_license_num AS operateur, pickup_datetime AS depart_a, dropoff_datetime AS arrivee_a,
        PULocationID AS zone_depart, DOLocationID AS zone_arrivee,
        trip_miles AS distance_miles, base_passenger_fare AS tarif_base,
        base_passenger_fare + {somme} + {col(c,'tips')} AS total_facture,
        base_passenger_fare + {somme} AS montant_hors_pourboire,
        {col(c,'cbd_congestion_fee')} AS peage_urbain, NULL AS mode_paiement,
        CASE WHEN base_passenger_fare > 0 AND {positives} THEN 'exact'
             ELSE 'incoherent' END AS controle_tarif
      FROM read_parquet('{fichier("fhvhv", mois)}')"""

REGLES = f"""
  CASE WHEN depart_a < CAST(mois_source || '-01' AS TIMESTAMP)
         OR depart_a >= CAST(mois_source || '-01' AS TIMESTAMP) + INTERVAL 1 MONTH
                                          THEN 'hors_periode'
       WHEN total_facture < 0             THEN 'total_negatif'
       WHEN duree_s < 0                   THEN 'duree_negative'
       WHEN rang > 1                      THEN 'doublon_strict'
  END AS motif_rejet,
  duree_s > 0 AND distance_miles * 3600.0 / duree_s <= {S['vitesse_max_mph']} AS duree_fiable,
  distance_miles > 0 AND distance_miles <= {S['distance_max_miles']}          AS distance_fiable"""

def main():
    con = connexion()
    union = " UNION ALL ".join([lire_yellow(con, m) for m in MOIS] + [lire_hvfhv(con, m) for m in MOIS])
    con.execute(f"""
      CREATE TABLE courses AS
      WITH u AS ({union}),
      t AS (SELECT *, date_diff('second', depart_a, arrivee_a) AS duree_s,
              hash(categorie, operateur, depart_a, arrivee_a, zone_depart, zone_arrivee,
                   distance_miles, montant_hors_pourboire) AS id_course FROM u),
      r AS (SELECT *, row_number() OVER (PARTITION BY id_course ORDER BY total_facture NULLS LAST, tarif_base NULLS LAST, mode_paiement NULLS LAST, controle_tarif, peage_urbain NULLS LAST, mois_source) AS rang FROM t)
      SELECT * EXCLUDE (rang), {REGLES} FROM r""")
    bilan = con.execute("""SELECT categorie, annee, coalesce(motif_rejet, 'gardee') AS decision,
        count(*) AS lignes FROM courses GROUP BY ALL ORDER BY ALL""").fetchdf()
    sortie = TRAITE / "fait_course"
    shutil.rmtree(sortie, ignore_errors=True)
    TRAITE.mkdir(parents=True, exist_ok=True)
    con.execute(f"""COPY (
      SELECT id_course, categorie, annee, operateur, depart_a, arrivee_a, zone_depart, zone_arrivee,
        distance_miles, tarif_base, total_facture, montant_hors_pourboire, peage_urbain, mode_paiement,
        controle_tarif, duree_fiable, distance_fiable,
        CASE WHEN duree_fiable THEN duree_s / 60.0 END AS duree_min,
        CASE WHEN duree_fiable AND distance_fiable
             THEN distance_miles * 3600.0 / duree_s END AS vitesse_mph,
        CASE WHEN hour(depart_a) < 6 THEN 'nuit' WHEN hour(depart_a) < 10 THEN 'matin'
             WHEN hour(depart_a) < 16 THEN 'journee' WHEN hour(depart_a) < 20 THEN 'soir'
             ELSE 'soiree' END AS tranche_horaire,
        zone_arrivee IN (SELECT LocationID FROM zones_peage) AS vers_zone_peage,
        CASE WHEN zone_depart = 264 OR zone_arrivee = 264 OR zone_depart IS NULL
                  OR zone_arrivee IS NULL THEN 'faible'
             WHEN zone_depart = 265 OR zone_arrivee = 265 THEN 'moyen'
             ELSE 'eleve' END AS confiance_zone,
        -- Détection sur les deux signes avant filtrage. Seule la positive est marquée.
        coalesce(total_facture > 0 AND
          (categorie, annee, operateur, depart_a, arrivee_a, zone_depart, zone_arrivee,
           distance_miles, round(total_facture, 2)) IN (
            SELECT (categorie, annee, operateur, depart_a, arrivee_a, zone_depart, zone_arrivee,
                    distance_miles, round(-total_facture, 2))
            FROM courses WHERE total_facture < 0), false) AS paire_opposee
      FROM courses WHERE motif_rejet IS NULL)
      TO '{sortie}' (FORMAT parquet, PARTITION_BY (categorie, annee))""")
    con.execute(f"""COPY (SELECT z.*, z.LocationID IN (SELECT LocationID FROM zones_peage)
      AS dans_zone_peage FROM zones z) TO '{TRAITE / 'dim_zone.parquet'}' (FORMAT parquet)""")
    con.execute(f"""COPY (SELECT categorie, annee, motif_rejet, count(*) AS lignes FROM courses
      WHERE motif_rejet IS NOT NULL GROUP BY ALL) TO '{TRAITE / 'rejets.csv'}' (HEADER)""")
    lues = con.execute("SELECT count(*) FROM courses").fetchone()[0]
    assert lues == int(bilan.lignes.sum()), "Des lignes ont disparu sans motif"
    assert con.execute(f"SELECT count(*) FROM read_parquet('{sortie}/**/*.parquet')").fetchone()[0] == int(bilan.loc[bilan.decision=='gardee','lignes'].sum())
    ecrire("bilan_regles.json", bilan.to_dict("records"))
    print(bilan.to_string(index=False))

if __name__ == "__main__":
    main()
