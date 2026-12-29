"""Tests des chemins et des archives, indépendants de DuckDB."""
import csv, hashlib, json, tempfile, unittest, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R/'src'))
from organisation_resultats import (chemin_resultat, partie, destination_ancienne,
    chemin_log, chemin_journal, racine_reproductibilite, INDEX)

class TestOrganisation(unittest.TestCase):
    def test_routage(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)
            for nom, lettre in INDEX.items():
                f = chemin_resultat(p, nom)
                self.assertEqual(f.parent, partie(p, lettre))
                self.assertTrue(f.parent.is_dir())
            self.assertEqual(chemin_resultat(p,'G2_risque.png').parent, partie(p,'G')/'figures')
            self.assertEqual(chemin_log(p,'etape7_ia').parent, partie(p,'F')/'execution_pipeline')
            self.assertEqual(chemin_journal(p), partie(p,'E')/'execution_pipeline/journal.json')

    def test_historique(self):
        self.assertEqual(destination_ancienne('CD_rejoue/mesures_D.json'),
                         Path('Partie_4_D/rejoue/mesures_D.json'))
        self.assertEqual(destination_ancienne('reproductibilite/run1/execution/etape3_transformer.log'),
                         Path('Partie_5_E/reproductibilite/run1/Partie_3_C/execution_pipeline/etape3_transformer.log'))

    def test_archives_reproductibles(self):
        base = racine_reproductibilite(R/'resultats')
        if not (base/'comparaison.json').exists(): self.skipTest('Aucune archive de reproductibilité')
        c = json.loads((base/'comparaison.json').read_text())
        self.assertTrue(c['identique'])
        for nom in ('run1','run2'):
            root=base/nom
            s=json.loads(chemin_resultat(root,'empreinte_E1.json',creer=False).read_text())
            self.assertEqual(s,c[nom])
            for f,h in s['sorties'].items():
                self.assertEqual(hashlib.sha256(chemin_resultat(root,f,creer=False).read_bytes()).hexdigest(),h)
            j=json.loads(chemin_journal(root).read_text())
            self.assertTrue(all(x['code']==0 for x in j['etapes']))

    def test_agregats(self):
        base=R/'resultats'
        path=chemin_resultat(base,'Q1_volumes.csv',creer=False)
        if not path.exists(): self.skipTest('Q1 non exécutée')
        with path.open(newline='') as f:
            self.assertEqual(sum(int(x['courses']) for x in csv.DictReader(f)),49_949_411)
        with chemin_resultat(base,'G3_publication.csv',creer=False).open(newline='') as f:
            d=csv.DictReader(f)
            self.assertNotIn('id_course',d.fieldnames)
            self.assertTrue(all(int(x['courses'])>=5 for x in d))


    def test_lanceur_routage(self):
        # Simulation technique du sous-processus pour vérifier uniquement le routage.
        # Aucun résultat métier réel n'est modifié.
        import os, run_all
        from unittest.mock import patch
        from types import SimpleNamespace
        from contextlib import redirect_stdout
        from io import StringIO
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            def faux_run(cmd, **kwargs):
                kwargs['stdout'].write("fixture de routage\n")
                if Path(cmd[-1]).stem=='empreinte':
                    f=chemin_resultat(Path(kwargs['env']['TLC_RESULTATS']),'empreinte_E1.json')
                    f.write_text('{"fixture":true}')
                return SimpleNamespace(returncode=0)
            with patch.dict(os.environ,{'TLC_RESULTATS':t}), patch.object(sys,'argv',['run_all.py','--reproductibilite','--sans-ia','--reutiliser-mta']), patch('run_all.mta_deja_verifie'), patch.object(run_all.platform,'platform',return_value='fixture'), patch.object(run_all.subprocess,'run',side_effect=faux_run), redirect_stdout(StringIO()):
                run_all.main()
            base=racine_reproductibilite(root)
            for n in ('run1','run2'):
                self.assertTrue(chemin_log(base/n,'etape3_transformer').exists())
                self.assertTrue(chemin_log(base/n,'etape8_vie_privee').exists())
                self.assertTrue(chemin_journal(base/n).exists())
            self.assertTrue(json.loads((base/'comparaison.json').read_text())['identique'])

if __name__ == '__main__': unittest.main()
