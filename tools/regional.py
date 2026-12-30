"""Public NZIP screening datasets. Never write row-level records to the project."""
import csv,gzip
from collections import Counter,defaultdict
from pathlib import Path
from lxml import html
def save(name,headers,rows):
    with open(Path("evidence",name+".csv"),"w",newline='') as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(headers.split())
        writer.writerows(rows)

def rates(counts):
    for year,regs in sorted(counts.items()):
        national=regs['CZ']
        total=sum(v[0] for v in national.values())
        for code,groups in sorted(regs.items()):
            n=sum(v[0] for v in groups.values())
            y=sum(v[1] for v in groups.values())
            assert n>=100 and 0<=y<=n
            direct=None
            if groups.keys()==national.keys() and all(v[0]>0 for v in groups.values()):
                direct=round(100*sum(national[k][0]*v[1]/v[0] for k,v in groups.items())/total,3)
            yield [year,code,names[code],n,y,round(100*y/n,3),direct]
def newcounts():
    return defaultdict(lambda:defaultdict(lambda:defaultdict(lambda:[0,0])))
def add(data,year,region,stratum,n,y):
    for code in (region,"CZ"):
        data[year][code][stratum][0]+=n
        data[year][code][stratum][1]+=y
names={'CZ':'Česko'}
data=newcounts()
with open('.cache/CZCOVERD') as f:
    for r in csv.DictReader(f):
        names[r['kraj_kod']]=r['kraj_nazev']
        add(data,r['rok'],r['kraj_kod'],(r['vek_kod'],r['pohlavi']),int(r['populace']),int(r['pocet_vysetrenych']))
save('screening-coverage','year code residence population covered crude_pct std_age_sex_pct',rates(data))
# ID is confined to this file. Collapse multiple colonoscopies to one indicator.
positive={}
linked={}
with gzip.open('.cache/CZFOLLOWD','rt') as f:
    rows=csv.reader(f)
    header=next(rows)
    assert header[1]=='vykon' and header[9]=='rok_toks'
    for r in rows:
        key=(r[0],r[9])
        if r[1]=='T':
            assert key not in positive
            positive[key]=(r[7],r[3],r[2])
            names.setdefault(r[7],r[8])
        else:
            assert r[1]=='K'
            week=int(r[12])
            assert 1<=week<=27
            linked[key]=min(week,linked.get(key,28))
assert linked.keys()<=positive.keys()
by_year=defaultdict(Counter)
for key in positive:
    earliest=linked.get(key,99)
    by_year[key[1]].update([w for w in [4,8,13,27,99] if earliest<=w])
save('screening-timing','year positive wk4 wk8 wk13 linked',([y,c[99],c[4],c[8],c[13],c[27]] for y,c in sorted(by_year.items())))
data=newcounts()
for key,(region,age,sex) in positive.items():
    add(data,key[1],region,(age,sex),1,int(key in linked))
save('screening-followup','year code residence positive linked_colonoscopy crude_pct std_age_sex_pct',rates(data))
wait={}
with open('.cache/CZWAITD') as f:
    for r in csv.DictReader(f):
        for code,field in [(r['kraj_kod'],'dny_prumer_kraj'),('CZ','dny_prumer_cr')]:
            key=(r['rok'],r['kvartal'],code)
            assert wait.setdefault(key,int(r[field]))==int(r[field])
save('screening-wait','year quarter code provider_region published_mean_days',([y,q,c,names[c],n] for (y,q,c),n in sorted(wait.items())))
rows=[]
for tr in html.parse('.cache/CZUNI2').xpath('//tr'):
    cells=[el.text_content().strip() for el in tr.xpath('./td')]
    if len(cells)==3 and cells[0].isdigit():
        year,n,y=map(int,cells)
        rows.append([year,n,y,round(100*y/n,3)])
assert len(rows)>=22 and rows[0][0]==2001
save('early-exit','entry_year entrants early_exit pct',rows)
