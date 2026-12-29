"""Audit de sensibilité sur les fichiers bruts, indépendant des rejets de E."""
from commun import *
from etape3_transformer import lire_yellow,lire_hvfhv
import csv
c=connexion()
c.execute("set threads=5")
assert c.execute("select count(*),count(distinct LocationID) from zones").fetchone()==(265,265)
RESULTATS.mkdir(exist_ok=True,parents=True)
out=open(chemin_resultat(RESULTATS, 'sensibilite.csv'),'w',encoding='utf8',newline='')
w=csv.writer(out)
w.writerow(['source','mois','exclusion','question','groupe','brut','sans','delta'])
for cat,read in [('yellow',lire_yellow),('fhvhv',lire_hvfhv)]:
 for m in MOIS:
    print(cat,m,flush=True)
    extra="passenger_count is null" if cat=='yellow' else "originating_base_num is null"
    if cat=='fhvhv': extra+=' OR on_scene_datetime is null'
    sql=read(c,m).replace("FROM read_parquet",f", ({extra}) as incomplet FROM read_parquet")
    c.execute(f"""create or replace temp table b as
    select zone_depart z,zone_arrivee a,depart_a t,dayofweek(depart_a) in (0,6) we,
    hour(depart_a) h,date_diff('second',depart_a,arrivee_a) s,distance_miles d,
    tarif_base f,montant_hors_pourboire p,total_facture total_amount, mode_paiement pay,incomplet,
    zone_arrivee in (select LocationID from zones_peage) cbd
    from ({sql})""")
    flags={'code0':'pay=0','incomplet':'incomplet','duree0':'s=0','negative':'s<0',
    'distance0':'d=0 and f>0','tarif_neg':'f<0','vitesse':'s>0 and d*3600/s>80',
    'date':f"strftime(t,'%Y-%m')<>'{m}'",'zones':'z in (264,265) or a in (264,265)',
    '264':'z=264 or a=264','265':'z=265 or a=265'}
    if cat=='yellow':
        flags['total_neg']='total_amount<0'
        flags['desaccord']='(pay=0) is distinct from incomplet'
    else: del flags['code0']
    queries=[
    "select 'total',count(*) from x",
    "select concat(we,'/',h),count(*) from x group by we,h",
    """select cast(z as varchar),count(*) from x where z between 1 and 263
    group by z order by 2 desc,z limit 10""",
    """select Borough,median(s)/60 from x join zones on z=LocationID
    where z between 1 and 263 and s>0 and d*3600/s<=80 group by Borough""",
    "select 'USD/mile',median(p/d) from x where d>0 and d<=200 and f>0",
    "select cast(cbd as varchar),count(*) from x where a between 1 and 263 group by cbd"]
    def calc(q,flag):
        return dict(c.execute('with x as (select * from b where ('+flag+') is not true) '+q).fetchall())
    base=[calc(q,'false') for q in queries]
    for name,flag in flags.items():
        for i,q in enumerate(queries):
            v=calc(q,flag)
            for g in sorted(set(v)|set(base[i])):
                a=base[i].get(g); b=v.get(g)
                w.writerow([cat,m,name,'Q'+str(i+1),g,a,b,b-a if None not in (a,b) else None])
    out.flush()
out.close()
