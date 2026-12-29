import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import pandas as pd
from etape7_ia import features,baseline,scores
from commun import TRAITE,RESULTATS
from organisation_resultats import chemin_resultat, partie
class TestIA(unittest.TestCase):
    def test_regles(self):
        d=pd.DataFrame(dict(duree_s=[600,-1,60],distance_miles=[2,2,500],tarif_base=[10,10,10],
             montant_hors_pourboire=[12,12,12],total_facture=[13,13,13],heure=[10,10,10]))
        self.assertEqual(baseline(d).tolist(),[0,1,1])
        self.assertTrue(pd.isna(features(d).vitesse.iloc[1]))
    def test_metriques(self):
        self.assertEqual(scores([0,1],[0,1])['f1'],1)
        self.assertEqual(scores([0,1],[0,0])['rappel'],0)
class TestIntegration(unittest.TestCase):
    @unittest.skipUnless((TRAITE/'fait_course').exists(),'Données intégrées absentes')
    def test_bilan(self):
        from commun_efg import vues
        c=vues(False)
        n,bad=c.execute("SELECT count(*),count(*) FILTER(WHERE total_facture<0 OR arrivee_a<depart_a) FROM fait").fetchone()
        self.assertEqual(n,49949411); self.assertEqual(bad,0)
    @unittest.skipUnless(chemin_resultat(RESULTATS,'G3_publication.csv').exists(),'G3 non exécuté')
    def test_privacy(self):
        d=pd.read_csv(chemin_resultat(RESULTATS,'G3_publication.csv'))
        self.assertTrue((d.courses>=5).all())
        self.assertNotIn('id_course',d.columns)
class TestResultats(unittest.TestCase):
    def test_questions(self):
        ref=Path(__file__).resolve().parents[1]/'reference'
        for p in sorted(partie(RESULTATS,'E').glob('Q*.csv')):
            if (ref/p.name).exists():
                pd.testing.assert_frame_equal(pd.read_csv(p),pd.read_csv(ref/p.name),check_dtype=False)
    def test_annotation(self):
        ann=Path(__file__).resolve().parents[1]/'annotations'
        if not (ann/'cas_a_annoter.csv').exists(): self.skipTest('F non exécuté')
        a=pd.read_csv(ann/'annotateur_A.csv'); b=pd.read_csv(ann/'annotateur_B.csv')
        self.assertEqual(len(a),300); self.assertEqual(len(b),50)
        self.assertTrue(a.case_id.is_unique); self.assertTrue(b.case_id.is_unique)
        self.assertTrue(set(b.case_id)<=set(a.case_id))
        self.assertNotIn('prediction_ia',a.columns)
    def test_qualite(self):
        p=chemin_resultat(RESULTATS,'qualite_avant_apres.csv')
        if not p.exists(): self.skipTest('E4 non exécuté')
        q=pd.read_csv(p)
        self.assertEqual(len(q),8)
        self.assertTrue((q.loc[q.phase=='apres','validite']==100).all())
        self.assertTrue((q.coherence_expliquee>=q.coherence_stricte).all())
        self.assertTrue((q.integrite_fk>=q.geo_exploitable).all())
class TestEvaluationTechnique(unittest.TestCase):
    def test_evaluateur_sur_fixture(self):
        # Cas artificiels uniquement dans un répertoire temporaire, jamais dans annotations.
        import tempfile
        from unittest.mock import patch
        import evaluer_ia as e
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); ids=[f'T{i:03d}' for i in range(200)]; labels=[i%2 for i in range(200)]
            pd.DataFrame(dict(case_id=ids,label=labels)).to_csv(p/'annotateur_A.csv',index=False)
            pd.DataFrame(dict(case_id=ids[:50],label=labels[:50])).to_csv(p/'annotateur_B.csv',index=False)
            pd.DataFrame(dict(case_id=ids,label_final=labels)).to_csv(p/'verite_terrain.csv',index=False)
            pd.DataFrame(dict(case_id=ids,categorie=['yellow']*200,annee=[2024]*200)).to_csv(p/'cas_a_annoter.csv',index=False)
            pd.DataFrame(dict(case_id=ids,categorie=['yellow']*200,annee=[2024]*200,prediction_ia=labels,prediction_regle=[0]*200)).to_csv(chemin_resultat(p,'F_predictions.csv'),index=False)
            with patch.object(e,'ANN',p),patch.object(e,'RESULTATS',p),patch.object(e,'ecrire') as w:
                from contextlib import redirect_stdout
                from io import StringIO
                with redirect_stdout(StringIO()): e.main()
                res=w.call_args.args[1]
                self.assertEqual(res['kappa'],1)
                self.assertEqual(res['ia']['f1'],1)
                self.assertEqual(res['cas'],200)
if __name__=='__main__': unittest.main()
