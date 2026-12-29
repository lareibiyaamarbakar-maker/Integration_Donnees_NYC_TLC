"""Section C : mesures pour C1, C3, C4, C5 et C6. A lancer apres etape3_transformer.py.
Ne modifie ni les fichiers bruts ni fait_course. Sorties : resultats/Partie_3_C/mesures_C.json et MESURES_C.md"""
from organisation_resultats import chemin_resultat
import json
import etape3_transformer as t3
from commun import MOIS, RESULTATS, TRAITE, connexion, ecrire, fichier

con = connexion()
con.execute(f"""CREATE VIEW fait AS SELECT * FROM read_parquet(
    '{TRAITE}/fait_course/**/*.parquet', hive_partitioning=true)""")
res, md = {}, ["# Mesures de la section C", ""]

def mesurer(cle, titre, sql):
    """Execute une requete, garde le resultat en JSON et l'ajoute au fichier Markdown."""
    df = con.execute(sql).fetchdf()
    res[cle] = json.loads(df.to_json(orient="records"))
    noms = list(df.columns)
    md.extend([f"## {titre}", "", "| " + " | ".join(noms) + " |", "|" + "---|" * len(noms)])
    md.extend("| " + " | ".join(str(v) for v in l) + " |" for l in df.itertuples(index=False))
    md.append("")
    print("\n" + titre + "\n" + df.to_string(index=False), flush=True)

def taille_mo(chemin):
    return round(sum(p.stat().st_size for p in chemin.rglob("*.parquet")) / 1e6, 1)

# C1 : schema en etoile contre table consolidee (noms de zones recopies sur chaque course)
plat = TRAITE / "consolidee_temp"
plat.mkdir(exist_ok=True)
con.execute(f"""COPY (SELECT f.*, d.Borough AS borough_depart, d.Zone AS nom_depart,
        a.Borough AS borough_arrivee, a.Zone AS nom_arrivee
    FROM fait f LEFT JOIN zones d ON zone_depart = d.LocationID
                LEFT JOIN zones a ON zone_arrivee = a.LocationID)
    TO '{plat / 'table.parquet'}' (FORMAT parquet)""")
etoile, consolidee = taille_mo(TRAITE / "fait_course"), taille_mo(plat)
(plat / "table.parquet").unlink()
plat.rmdir()
mesurer("C1", "C1. Taille sur disque (Mo)", f"""SELECT {etoile} AS etoile_mo, {consolidee} AS consolidee_mo,
    round(100.0 * ({consolidee} - {etoile}) / {etoile}, 1) AS surcout_pct""")

# C3 : le pourboire Yellow est-il declare pour tous les modes de paiement ?
yellow = " UNION ALL ".join(f"""SELECT {m[:4]} AS annee, payment_type, tip_amount
    FROM read_parquet('{fichier('yellow', m)}')""" for m in MOIS)
mesurer("C3_pourboires", "C3. Yellow brut : part des courses avec pourboire, par mode de paiement", f"""
    SELECT annee, payment_type, count(*) AS courses,
        round(100.0 * count(*) FILTER (WHERE tip_amount > 0) / count(*), 2) AS avec_pourboire_pct
    FROM ({yellow}) GROUP BY ALL ORDER BY ALL""")

# C3 : le total Yellow est-il egal a la somme de ses composantes ?
brut = " UNION ALL ".join(t3.lire_yellow(con, m) for m in MOIS)
mesurer("C3_total_brut", "C3. Yellow brut : controle du total", f"""
    SELECT annee, controle_tarif, count(*) AS courses,
        round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY annee), 2) AS pct
    FROM ({brut}) GROUP BY annee, controle_tarif ORDER BY annee, controle_tarif""")
mesurer("C3_total_apres", "C3. Yellow apres les regles : controle du total", """
    WITH n AS (SELECT annee, controle_tarif, count(*) AS courses FROM fait
               WHERE categorie = 'yellow' GROUP BY annee, controle_tarif),
         total AS (SELECT annee, sum(courses) AS toutes FROM n GROUP BY annee)
    SELECT annee, controle_tarif, courses, round(100.0 * courses / toutes, 2) AS pct
    FROM n JOIN total USING (annee) ORDER BY annee, controle_tarif""")

# C4 : lignes ecartees par motif, puis lignes gardees mais signalees
bilan = chemin_resultat(RESULTATS, 'bilan_regles.json')
mesurer("C4_ecartees", "C4. Lignes gardees et ecartees par motif", f"""
    SELECT categorie, annee, decision, lignes,
        round(100.0 * lignes / sum(lignes) OVER (PARTITION BY categorie, annee), 3) AS pct
    FROM read_json('{bilan}') ORDER BY ALL""")
mesurer("C4_signalees", "C4. Lignes gardees mais signalees (les motifs se recoupent)", """
    SELECT categorie, annee, count(*) AS gardees,
        count(*) FILTER (WHERE arrivee_a = depart_a) AS duree_nulle_videe,
        count(*) FILTER (WHERE arrivee_a > depart_a AND NOT duree_fiable) AS vitesse_sup_seuil,
        count(*) FILTER (WHERE distance_miles = 0) AS distance_nulle,
        count(*) FILTER (WHERE distance_miles > 0 AND NOT distance_fiable) AS distance_sup_seuil,
        count(*) FILTER (WHERE tarif_base < 0) AS tarif_negatif_total_positif,
        count(*) FILTER (WHERE mode_paiement = 0) AS code_0,
        count(*) FILTER (WHERE paire_opposee) AS paire_opposee,
        count(*) FILTER (WHERE confiance_zone <> 'eleve') AS zones_264_265
    FROM fait GROUP BY ALL ORDER BY ALL""")
mesurer("C4_controles", "C4. Controles : toutes ces valeurs doivent etre 0", """
    SELECT categorie, annee,
        count(*) FILTER (WHERE total_facture < 0) AS totaux_negatifs,
        count(*) FILTER (WHERE arrivee_a < depart_a) AS durees_negatives,
        count(*) FILTER (WHERE month(depart_a) <> 5 OR year(depart_a) <> annee) AS hors_periode,
        count(*) - count(DISTINCT id_course) AS doublons,
        count(*) FILTER (WHERE duree_min <= 0) AS durees_calculees_non_positives
    FROM fait GROUP BY ALL ORDER BY ALL""")

# C5 : les variables derivees sont-elles calculables, et avec quelles valeurs ?
mesurer("C5", "C5. Variables derivees : couverture (%) et medianes", """
    SELECT categorie, annee, round(100.0 * count(duree_min) / count(*), 2) AS duree_pct,
        round(median(duree_min), 2) AS duree_mediane_min,
        round(100.0 * count(vitesse_mph) / count(*), 2) AS vitesse_pct,
        round(median(vitesse_mph), 2) AS vitesse_mediane_mph,
        round(100.0 * count(*) FILTER (WHERE vers_zone_peage) / count(*), 2) AS vers_peage_pct
    FROM fait GROUP BY ALL ORDER BY ALL""")
mesurer("C5_tranches", "C5. Repartition par tranche horaire (%)", """
    SELECT categorie, annee, tranche_horaire,
        round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY categorie, annee), 2) AS pct
    FROM fait GROUP BY categorie, annee, tranche_horaire
    ORDER BY categorie, annee, tranche_horaire""")

# C6 : niveau de confiance geographique
mesurer("C6", "C6. Confiance geographique", """
    SELECT categorie, annee, confiance_zone, count(*) AS courses,
        round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY categorie, annee), 3) AS pct
    FROM fait GROUP BY categorie, annee, confiance_zone
    ORDER BY categorie, annee, confiance_zone""")

ecrire("mesures_C.json", res)
(chemin_resultat(RESULTATS, 'MESURES_C.md')).write_text("\n".join(md), encoding="utf-8")
print("\nTermine : resultats/Partie_3_C/MESURES_C.md")
