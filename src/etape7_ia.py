"""F : échantillonnage reproductible, apprentissage non supervisé et cas à annoter."""
from commun_efg import *
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import precision_recall_fscore_support,confusion_matrix
import sklearn, pickle, time, hashlib
ANN=RACINE/'annotations'
G=CFG['graine']
FEATURES=['duree_s','distance_miles','tarif_base','montant_hors_pourboire','vitesse','prix_mile','heure']
BASE=['duree_s','distance_miles','tarif_base','montant_hors_pourboire','total_facture','heure']
PARAM=dict(n_estimators=200,max_samples=2048,contamination=0.01,random_state=G,n_jobs=2)

def features(df):
    x=df.copy()
    x['vitesse']=np.where(x.duree_s>0,x.distance_miles*3600/x.duree_s,np.nan)
    x['prix_mile']=np.where(x.distance_miles>0,x.montant_hors_pourboire/x.distance_miles,np.nan)
    return x[FEATURES].replace([np.inf,-np.inf],np.nan)

def baseline(d):
    return ((d.duree_s<=0)|(d.distance_miles<=0)|(d.distance_miles>S['distance_max_miles'])|
        ((d.duree_s>0)&(d.distance_miles*3600/d.duree_s>S['vitesse_max_mph']))|
        (d.total_facture<0)|(d.tarif_base<0)|d[BASE].isna().any(axis=1)).astype(int)

def scores(y,p):
    a,b,f,_=precision_recall_fscore_support(y,p,average='binary',zero_division=0)
    return dict(precision=float(a),rappel=float(b),f1=float(f),matrice=confusion_matrix(y,p,labels=[0,1]).tolist())

def main():
    c=connexion(); ANN.mkdir(exist_ok=True); RESULTATS.mkdir(exist_ok=True)
    cases=[]; bench=[]; model_info=[]; models={}; erreurs=[]
    for cat,fn in [('yellow',lire_yellow),('hvfhv',lire_hvfhv)]:
        tr=[]; te=[]
        n=CFG['ia']['taille_entrainement']//(2*len(MOIS))
        for m in MOIS:
            # Hash distinct de la clé métier, départ et arrivée non exportés.
            q=f"""WITH s AS (SELECT *,hash({CLE}) AS cle FROM ({fn(c,m)})),
              t AS (SELECT cle,categorie,annee,date_diff('second',depart_a,arrivee_a) duree_s,
                distance_miles,tarif_base,montant_hors_pourboire,total_facture,hour(depart_a) heure
                FROM s QUALIFY row_number() OVER(PARTITION BY cle ORDER BY total_facture NULLS LAST,tarif_base NULLS LAST)=1)
              SELECT * FROM t ORDER BY hash(cle,{G}),cle LIMIT {n+4000}"""
            d=c.execute(q).fetchdf()
            tr.append(d.iloc[:n].copy()); te.append(d.iloc[n:].copy())
        train=pd.concat(tr,ignore_index=True); test=pd.concat(te,ignore_index=True)
        assert not set(train.cle)&set(test.cle)
        x=features(train); med=x.median().fillna(0)
        t=time.perf_counter(); model=IsolationForest(**PARAM).fit(x.fillna(med)); elapsed=time.perf_counter()-t
        models[cat]=(model,med)
        test['score']=-model.decision_function(features(test).fillna(med))
        test['prediction_ia']=(test.score>0).astype(int)
        test['prediction_regle']=baseline(test)
        model_info.append(dict(categorie=cat,n_train=len(train),n_candidats=len(test),temps_s=elapsed,
          empreinte_entrainement=hashlib.sha256(train.to_csv(index=False).encode()).hexdigest(),
          taux_ia=float(test.prediction_ia.mean()),taux_regle=float(test.prediction_regle.mean())))
        # Test technique contrôlé : anomalies injectées, pas une vérité terrain humaine.
        normal=test[(baseline(test)==0)&(test.duree_s>=120)&(test.distance_miles>=0.5)].sample(n=300,random_state=G).copy()
        corrupt=normal.copy()
        for i,idx in enumerate(corrupt.index):
            if i%3==0: corrupt.loc[idx,'duree_s']=-60
            elif i%3==1: corrupt.loc[idx,'distance_miles']=500
            else: corrupt.loc[idx,'montant_hors_pourboire']=10000
        synth=pd.concat([normal,corrupt],ignore_index=True); y=[0]*len(normal)+[1]*len(corrupt)
        p=(model.predict(features(synth).fillna(med))==-1).astype(int)
        bench.append(dict(categorie=cat,n=len(y),regles=scores(y,baseline(synth)),ia=scores(y,p)))
        detail=synth[BASE].copy()
        detail['categorie']=cat
        detail['injection']=['aucune']*len(normal)+[['duree_negative','distance_500','montant_10000'][i%3] for i in range(len(corrupt))]
        detail['label_injection']=y
        detail['prediction_ia']=p
        detail['prediction_regle']=baseline(synth)
        erreurs.append(detail[(detail.label_injection!=detail.prediction_ia)|(detail.label_injection!=detail.prediction_regle)])
        # 150 par catégorie, 75 par année : enrichissement des désaccords, complété aléatoirement.
        for year,group in test.groupby('annee'):
            quota=CFG['ia']['cas_a_annoter']//(2*len(MOIS))
            picked=[]
            for (a,b),g in group.groupby(['prediction_regle','prediction_ia']):
                picked.append(g.sample(n=min(len(g),quota//4),random_state=G))
            chosen=pd.concat(picked)
            rest=group.drop(chosen.index)
            chosen=pd.concat([chosen,rest.sample(n=quota-len(chosen),random_state=G)])
            cases.append(chosen)
    d=pd.concat(cases,ignore_index=True).sample(frac=1,random_state=G).reset_index(drop=True)
    d['case_id']=[f'C{i+1:03d}' for i in range(len(d))]
    public=['case_id','categorie','annee',*BASE]
    fcas=ANN/'cas_a_annoter.csv'
    nouveau=d[public].to_csv(index=False)
    if fcas.exists() and fcas.read_text(encoding='utf8')!=nouveau:
        raise ValueError('Échantillon différent : ne pas réutiliser des annotations anciennes.')
    fcas.write_text(nouveau,encoding='utf8')
    pd.concat(erreurs,ignore_index=True).to_csv(chemin_resultat(RESULTATS, 'F_erreurs_injection.csv'),index=False)
    for name,sub in [('annotateur_A',d),('annotateur_B',d.sample(n=CFG['ia']['cas_doubles'],random_state=G))]:
        f=ANN/f'{name}.csv'
        if not f.exists(): sub[public].assign(label='',justification='').to_csv(f,index=False)
    if not (ANN/'verite_terrain.csv').exists():
        d[['case_id']].assign(label_final='',justification='').to_csv(ANN/'verite_terrain.csv',index=False)
    d[['case_id','categorie','annee','prediction_ia','prediction_regle','score']].to_csv(chemin_resultat(RESULTATS, 'F_predictions.csv'),index=False)
    with (chemin_resultat(RESULTATS, 'modeles_ia.pkl')).open('wb') as f: pickle.dump(models,f)
    ecrire('F_modele.json',dict(version=sklearn.__version__,graine=G,features=FEATURES,parametres=PARAM,
       modeles=model_info,cas=len(d),test_injection=bench,statut='annotation humaine en attente'))
    print('IA entraînée; cas à annoter:',len(d))
if __name__=='__main__': main()
