"""E5 : exécute précisément les 6 requêtes A4 et conserve les résultats."""
from commun_efg import *
import re
def main():
    c=vues(False)
    texte=(RACINE/'sql/questions_A4_E5.sql').read_text(encoding='utf8')
    parts=re.split(r'^-- (Q[1-6]_\w+)\s*$',texte,flags=re.M)
    assert len(parts)==13
    data={}
    for nom,sql in zip(parts[1::2],parts[2::2]):
        df=export(c,nom,sql.strip())
        data[nom]=json.loads(df.to_json(orient='records'))
        print(nom,len(df))
    ecrire('analyses.json',data)
if __name__=='__main__': main()
