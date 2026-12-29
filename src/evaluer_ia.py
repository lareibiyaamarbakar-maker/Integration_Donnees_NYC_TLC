"""F3/F4/F5 : évaluation seulement quand les vraies annotations sont renseignées."""
from commun import *
import pandas as pd
from sklearn.metrics import cohen_kappa_score
from etape7_ia import scores,ANN
def lire(nom,col):
    x=pd.read_csv(ANN/nom)
    if x.case_id.duplicated().any(): raise ValueError(f'Doublon dans {nom}')
    x=x.dropna(subset=[col])
    if not x[col].isin([0,1]).all(): raise ValueError('Labels attendus : 0 ou 1')
    return x[['case_id',col]].astype({col:int})
def main():
    a=lire('annotateur_A.csv','label').rename(columns={'label':'a'})
    b=lire('annotateur_B.csv','label').rename(columns={'label':'b'})
    double=a.merge(b,on='case_id')
    gold=lire('verite_terrain.csv','label_final')
    p=pd.read_csv(chemin_resultat(RESULTATS, 'F_predictions.csv'))
    if len(double)<50 or len(gold)<200:
        print(f'F3 incomplet : {len(gold)} cas finaux, {len(double)} doubles. Aucune performance humaine inventée.')
        ecrire('F_evaluation.json',dict(statut='en_attente',cas=len(gold),doubles=len(double)))
        return
    assert set(gold.case_id)<=set(p.case_id) and set(gold.case_id)<=set(a.case_id)
    assert set(double.case_id)<=set(gold.case_id)
    d=gold.merge(p,on='case_id',validate='one_to_one')
    k=cohen_kappa_score(double.a,double.b)
    res=dict(statut='annote',cas=len(d),doubles=len(double),kappa=None if pd.isna(k) else float(k),
      accord=float((double.a==double.b).mean()),regles=scores(d.label_final,d.prediction_regle),ia=scores(d.label_final,d.prediction_ia))
    ecrire('F_evaluation.json',res)
    d[(d.label_final!=d.prediction_ia)|(d.label_final!=d.prediction_regle)].head(5).merge(
      pd.read_csv(ANN/'cas_a_annoter.csv'),on=['case_id','categorie','annee']).to_csv(chemin_resultat(RESULTATS, 'F_erreurs.csv'),index=False)
    print(res)
if __name__=='__main__': main()
