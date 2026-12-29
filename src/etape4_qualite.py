"""E3/E4 : mêmes définitions sur le brut harmonisé et le raffiné."""
from commun_efg import *
import pandas as pd

def main():
    c=vues()
    frames=[]
    essential=['operateur','depart_a','arrivee_a','zone_depart','zone_arrivee','distance_miles','tarif_base','montant_hors_pourboire']
    compl=" + ".join(f"count({x})" for x in essential)
    mois_ok=' OR '.join(f"(annee={m[:4]} AND strftime(depart_a,'%Y-%m')='{m}')" for m in MOIS)
    for phase,t in [('avant','brut'),('apres','fait')]:
        key=f"hash({CLE})" if t=='brut' else 'id_course'
        df=c.execute(f"""
        SELECT '{phase}' phase,categorie,annee,count(*) lignes,
          100.0*({compl}+count(mode_paiement) FILTER(WHERE categorie='yellow'))/
            (count(*)*(8+CASE WHEN categorie='yellow' THEN 1 ELSE 0 END)) completude,
          100.0*count(DISTINCT {key})/count(*) unicite,
          100.0*count(*) FILTER(WHERE total_facture>=0 AND arrivee_a>=depart_a
            AND ({mois_ok}))/count(*) validite,
          100.0*count(*) FILTER(WHERE controle_tarif='exact')/count(*) coherence_stricte,
          100.0*count(*) FILTER(WHERE controle_tarif IN ('exact','surcharge_absente','surcharge_dans_extra'))/count(*) coherence_expliquee,
          100.0*count(*) FILTER(WHERE zone_depart IN (SELECT LocationID FROM dim_zone)
            AND zone_arrivee IN (SELECT LocationID FROM dim_zone))/count(*) integrite_fk,
          100.0*count(*) FILTER(WHERE zone_depart BETWEEN 1 AND 263 AND zone_arrivee BETWEEN 1 AND 263)/count(*) geo_exploitable
        FROM {t} GROUP BY categorie,annee ORDER BY categorie,annee""").fetchdf()
        frames.append(df)
    out=pd.concat(frames,ignore_index=True)
    out.to_csv(chemin_resultat(RESULTATS, 'qualite_avant_apres.csv'),index=False)
    ecrire('qualite.json',out.to_dict('records'))
    b=pd.read_json(chemin_resultat(RESULTATS, 'bilan_regles.json'))
    b['pct']=100*b.lignes/b.groupby(['categorie','annee']).lignes.transform('sum')
    b.to_csv(chemin_resultat(RESULTATS, 'E3_bilan.csv'),index=False)
    counts=export(c,'E3_signales',"""SELECT categorie,annee,count(*) gardees,
      count(*) FILTER(WHERE NOT duree_fiable) duree_invalidee,
      count(*) FILTER(WHERE NOT distance_fiable) distance_signalee,
      count(*) FILTER(WHERE paire_opposee) paire_opposee,
      count(*) FILTER(WHERE controle_tarif='incoherent') tarif_incoherent,
      count(*) FILTER(WHERE confiance_zone<>'eleve') geo_reduite
      FROM fait GROUP BY ALL ORDER BY ALL""")
    assert int(b.lignes.sum())==int(out[out.phase=='avant'].lignes.sum())
    assert int(b[b.decision=='gardee'].lignes.sum())==int(out[out.phase=='apres'].lignes.sum())
    print(out.to_string(index=False))
if __name__=='__main__': main()
