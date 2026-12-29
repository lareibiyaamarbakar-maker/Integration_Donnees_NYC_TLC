"""E6 : rapport officiel Trips Per Day x jours du mois (approximation arrondie)."""
from commun_efg import *
import pandas as pd, calendar, urllib.request, hashlib
URL='https://www.nyc.gov/assets/tlc/downloads/csv/data_reports_monthly.csv'
def main():
    p=RACINE/'docs/tlc_mensuel.csv'
    if not p.exists():
        with urllib.request.urlopen(URL,timeout=90) as r: p.write_bytes(r.read())
    df=pd.read_csv(p)
    rows=[]; c=vues()
    for m in MOIS:
        year,month=map(int,m.split('-')); days=calendar.monthrange(year,month)[1]
        for cat,cl in [('yellow','Yellow'),('hvfhv','FHV - High Volume')]:
            f=df[(df['Month/Year']==m)&(df['License Class']==cl)]
            if len(f)!=1: raise ValueError(f'Rapport incomplet {m} {cl}')
            daily=int(str(f.iloc[0]['Trips Per Day']).replace(',',''))
            approx=daily*days
            raw=c.execute(f"SELECT count(*) FROM brut WHERE categorie='{cat}' AND annee={year}").fetchone()[0]
            clean=c.execute(f"SELECT count(*) FROM fait WHERE categorie='{cat}' AND annee={year}").fetchone()[0]
            rows.append(dict(categorie=cat,annee=year,jour_officiel=daily,jours=days,estimation_mois=approx,
                brut=raw,integre=clean,ecart_brut_pct=100*(raw/approx-1),ecart_integre_pct=100*(clean/approx-1)))
    pd.DataFrame(rows).to_csv(chemin_resultat(RESULTATS, 'E6_comparaison_TLC.csv'),index=False)
    ecrire('E6_comparaison_TLC.json',dict(url=URL,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
      note='Estimation mensuelle à partir des moyennes journalières arrondies; définitions et révisions potentiellement différentes.',resultats=rows))
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__': main()
