from organisation_resultats import chemin_resultat
from commun import RESULTATS
import csv
with open(chemin_resultat(RESULTATS, 'sensibilite.csv'),encoding='utf8') as f:
    data=list(csv.DictReader(f))
groupes=['total','false/18','237','Bronx','USD/mile','true']
with open(chemin_resultat(RESULTATS, 'matrice_B8.csv'),'w',encoding='utf8',newline='') as f:
    w=csv.writer(f)
    w.writerow(['source','mois','exclusion','Q1_volume','Q2_semaine18','Q3_zone237','Q4_Bronx_min','Q5_USD_mile','Q6_CBD'])
    for cle in sorted({(r['source'],r['mois'],r['exclusion']) for r in data}):
        row=list(cle)
        for i,g in enumerate(groupes,1):
            a=[r['delta'] for r in data if (r['source'],r['mois'],r['exclusion'])==cle and r['question']=='Q'+str(i) and r['groupe']==g]
            if (i==4 and cle[2] in ['duree0','negative','vitesse']) or (i==5 and cle[2] in ['distance0','tarif_neg']):v='EXCLU'
            elif not a or not a[0]: v='HORS TOP' if i==3 else 'ND'
            else: v=a[0]
            row.append(v)
        w.writerow(row)
