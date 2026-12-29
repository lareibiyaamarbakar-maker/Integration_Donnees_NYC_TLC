"""G2/G3 : évalue les groupes rares, produit uniquement des agrégats publiables."""
from commun_efg import *
import pandas as pd
def main():
    c=vues(False); k=S['k_anonymat']; frames=[]
    c.execute("""CREATE VIEW geo AS SELECT f.*,d.Borough bd,a.Borough ba
        FROM fait f LEFT JOIN dim_zone d ON zone_depart=d.LocationID
        LEFT JOIN dim_zone a ON zone_arrivee=a.LocationID""")
    niveaux={'zone_heure':"zone_depart,zone_arrivee,date_trunc('hour',depart_a)",
      'zone_tranche':"zone_depart,zone_arrivee,CAST(depart_a AS DATE),tranche_horaire",
      'zone_jour':"zone_depart,zone_arrivee,CAST(depart_a AS DATE)",
      'borough_heure':"bd,ba,date_trunc('hour',depart_a)"}
    for nom,cols in niveaux.items():
        frames.append(c.execute(f"""WITH g AS (SELECT categorie,annee,{cols},count(*) n FROM geo GROUP BY ALL)
           SELECT '{nom}' niveau,categorie,annee,count(*) groupes,
           count(*) FILTER(WHERE n<{k}) groupes_a_risque,
           coalesce(sum(n) FILTER(WHERE n<{k}),0)::BIGINT courses_a_risque,
           sum(n)::BIGINT courses,100.0*coalesce(sum(n) FILTER(WHERE n<{k}),0)/sum(n) pct_courses_a_risque
           FROM g GROUP BY ALL ORDER BY categorie,annee""").fetchdf())
    export(c,'G2_global',f"""WITH g AS (SELECT zone_depart,zone_arrivee,date_trunc('hour',depart_a) heure,count(*) n FROM fait GROUP BY ALL)
      SELECT count(*) groupes,count(*) FILTER(WHERE n<{k}) groupes_a_risque,
      sum(n) FILTER(WHERE n<{k})::BIGINT courses_a_risque,sum(n)::BIGINT courses,
      100.0*sum(n) FILTER(WHERE n<{k})/sum(n) pct_courses_a_risque FROM g""")
    out=pd.concat(frames,ignore_index=True)
    out.to_csv(chemin_resultat(RESULTATS, 'vie_privee.csv'),index=False)
    ecrire('vie_privee.json',out.to_dict('records'))
    export(c,'G3_publication',f"""SELECT categorie,annee,bd borough_depart,ba borough_arrivee,
      tranche_horaire,count(*) courses FROM geo
      WHERE confiance_zone='eleve' GROUP BY ALL HAVING count(*)>={k} ORDER BY ALL""")
    print(out.to_string(index=False))
if __name__=='__main__': main()
