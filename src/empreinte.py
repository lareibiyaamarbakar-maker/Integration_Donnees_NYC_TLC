"""E1: signature logique indépendante du nombre de fichiers et de l'ordre."""
from commun_efg import *
import hashlib
from organisation_resultats import partie
def main():
    c=vues(False)
    sig={}
    for table in ('fait','dim_zone'):
        cols=[r[0] for r in c.execute(f'DESCRIBE {table}').fetchall()]
        # agrégats de hachage complémentaires, par partition; version DuckDB figée
        group='categorie,annee,' if table=='fait' else ''
        h='hash('+','.join('"'+x+'"' for x in cols)+')'
        q=f'SELECT {group} count(*),sum({h})::VARCHAR,bit_xor({h})::VARCHAR FROM {table} '+('GROUP BY categorie,annee ORDER BY categorie,annee' if group else '')
        sig[table]={'schema':c.execute(f'DESCRIBE {table}').fetchall(),'signature':c.execute(q).fetchall()}
    sig['config_sha256']=hashlib.sha256((RACINE/'config/config.yaml').read_bytes()).hexdigest()
    sig['sources']={p.name:hashlib.file_digest(p.open('rb'),'sha256').hexdigest() for p in sorted(BRUT.iterdir()) if p.is_file() and not p.name.endswith('.part')}
    sig['sorties']={}
    for p in sorted(p for lettre in ('E','G') for p in partie(RESULTATS,lettre).glob('*.csv')):
        if p.name.startswith(('Q','E3','E6','qualite','vie_privee','G2','G3')):
            sig['sorties'][p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    ecrire('empreinte_E1.json',sig)
    print(sig)
if __name__=='__main__': main()
