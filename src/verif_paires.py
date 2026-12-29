"""Contrôle du marquage Yellow et calcul de la sensibilité de Q1."""
from organisation_resultats import chemin_resultat
from commun import TRAITE, RESULTATS, connexion, ecrire

def main():
    con = connexion()
    con.execute(f"""CREATE VIEW fait AS SELECT * FROM read_parquet(
        '{TRAITE}/fait_course/**/*.parquet', hive_partitioning=true)""")
    volumes = con.execute("""
        SELECT annee, count(*) AS gardees,
               count(*) FILTER (WHERE paire_opposee) AS positives_a_verifier,
               count(*) FILTER (WHERE NOT paire_opposee) AS sans_ces_courses
        FROM fait WHERE categorie = 'yellow' GROUP BY annee ORDER BY annee
    """).fetchdf()
    modes = con.execute("""
        SELECT annee, mode_paiement, count(*) AS courses
        FROM fait WHERE categorie = 'yellow' AND paire_opposee
        GROUP BY ALL ORDER BY annee, courses DESC, mode_paiement
    """).fetchdf()
    invalides = con.execute("""SELECT count(*) FROM fait WHERE
        paire_opposee IS NULL OR total_facture < 0 OR
        (paire_opposee AND (total_facture IS NULL OR total_facture <= 0))""").fetchone()[0]
    if invalides:
        raise ValueError(f"{invalides} lignes incompatibles avec les règles de signe")
    for r in volumes.itertuples():
        if r.gardees != r.positives_a_verifier + r.sans_ces_courses:
            raise ValueError("Bilan incohérent")
        if modes.loc[modes.annee == r.annee, 'courses'].sum() != r.positives_a_verifier:
            raise ValueError("Répartition par paiement incohérente")
    print(volumes.to_string(index=False))
    print(modes.to_string(index=False))
    taux = {}
    if len(volumes) == 2:
        for k in ('gardees', 'sans_ces_courses'):
            a, b = map(int, volumes[k])
            if a:
                taux[k] = 100 * (b / a - 1)
                print(f"Évolution {k} : {taux[k]:+.4f} %")
    ecrire('verification_paires.json', dict(volumes=volumes.to_dict('records'),
        paiements=modes.to_dict('records'), evolution_pct=taux))
    volumes.to_csv(chemin_resultat(RESULTATS, 'paires_volumes.csv'), index=False)
    modes.to_csv(chemin_resultat(RESULTATS, 'paires_paiements.csv'), index=False)
    print('Résultats dans', RESULTATS)

if __name__ == '__main__':
    main()
