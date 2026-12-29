"""Graphiques E/G à partir des agrégats (aucune donnée individuelle)."""
from organisation_resultats import racine_resultats, chemin_resultat
RESULTATS=racine_resultats()
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','figure.dpi':150})
    colors=['#D7A11C','#126D85']
    def read(name):return pd.read_csv(chemin_resultat(RESULTATS,f'{name}.csv'))
    def finish(fig,n):
        fig.tight_layout();fig.savefig(chemin_resultat(RESULTATS,f'{n}.png'),bbox_inches='tight');plt.close(fig)
    for name,value,title,ylabel in [('Q1_volumes','courses','Q1 — Volumes intégrés','Courses'),('Q5_prix_mile','dollars_par_mile','Q5 — Prix médian hors pourboire par mile','USD/mile')]:
        fig,ax=plt.subplots(figsize=(7,4))
        read(name).pivot(index='annee',columns='categorie',values=value)[['yellow','hvfhv']].plot.bar(ax=ax,color=colors,rot=0)
        ax.set(title=title,ylabel=ylabel,xlabel='Année');ax.legend(title='Catégorie');finish(fig,name)
    d=read('Q2_heures');fig,axs=plt.subplots(1,2,figsize=(10,4),sharey=False)
    for ax,cat in zip(axs,['yellow','hvfhv']):
        for (year,wk),g in d[d.categorie==cat].groupby(['annee','week_end']):
            ax.plot(g.heure,g.courses,label=f'{year} '+('week-end' if wk else 'semaine'))
        ax.set(title=cat,xlabel='Heure',ylabel='Courses');ax.legend(fontsize=8)
    fig.suptitle('Q2 — Volumes horaires (non normalisés par jour)');finish(fig,'Q2_heures')
    d=read('Q3_top_zones');fig,axs=plt.subplots(2,2,figsize=(11,9))
    for ax,((cat,year),g) in zip(axs.flat,d.groupby(['categorie','annee'])):
        g.sort_values('departs').plot.barh(x='Zone',y='departs',ax=ax,legend=False,color=colors[cat=='hvfhv'])
        ax.set(title=f'{cat} {year}',ylabel='',xlabel='Départs')
    fig.suptitle('Q3 — Top 10 des zones de départ');finish(fig,'Q3_top_zones')
    d=read('Q4_duree');fig,ax=plt.subplots(figsize=(10,5))
    d.pivot(index='Borough',columns=['categorie','annee'],values='duree_mediane_min').plot.bar(ax=ax,rot=20)
    ax.set(title='Q4 — Durée médiane par borough',ylabel='Minutes',xlabel='');ax.legend(fontsize=8);finish(fig,'Q4_duree')
    d=read('Q6_peage');fig,ax=plt.subplots(figsize=(7,4))
    d.pivot(index='categorie',columns='vers_zone_peage',values='evolution_pct').plot.bar(ax=ax,rot=0,color=['#93AAB1','#126D85'])
    ax.axhline(0,color='black',lw=.7);ax.set(title='Q6 — Évolution des destinations 2024–2025',ylabel='Variation (%)',xlabel='');ax.legend(title='Vers zone péage');finish(fig,'Q6_peage')
    d=read('qualite_avant_apres');d=d[d.categorie=='yellow'];fig,ax=plt.subplots(figsize=(8,4))
    d['groupe']=d.annee.astype(str)+' '+d.phase
    d.set_index('groupe')[['validite','coherence_stricte','coherence_expliquee']].plot.bar(ax=ax,rot=15)
    ax.set(title='E4 — Qualité Yellow, définitions constantes',ylabel='Pourcentage',xlabel='',ylim=(0,105));ax.legend(fontsize=8);finish(fig,'E4_qualite')
    d=read('vie_privee');fig,ax=plt.subplots(figsize=(9,4))
    d.pivot(index='niveau',columns=['categorie','annee'],values='pct_courses_a_risque').reindex(['zone_heure','zone_tranche','zone_jour','borough_heure']).plot.bar(ax=ax,rot=15)
    ax.set(title='G2 — Courses dans des groupes de moins de 5',ylabel='Pourcentage',xlabel='');ax.legend(fontsize=8);finish(fig,'G2_risque')
if __name__=='__main__':main()
