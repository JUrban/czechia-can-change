"""Reconcile repeated OP TAK Call I rows in seven public Lists of Operations."""
import csv, re, zipfile
from collections import defaultdict, Counter
from decimal import Decimal as D
from datetime import date,timedelta
from pathlib import Path
from lxml import etree

keys={key:f'2026-{month:02d}-01' for month,key in enumerate('DGJUN DGJUL DGAUG DGSEP DGOCT DGNOV DGDEC'.split(),6)}
prefix='CZ.01.03.01/01/23_034/'
cols='H I L R S T U V AA AB AC AD AE AF AG AH AI'.split()
labels='project title status legal_act actual_start planned_end actual_end nuts3 total eligible eu national_public private eligible_in_claims eu_in_claims public_in_claims private_in_claims'.split()

def subset(key,prefix=prefix):
    # Filter by the project identifier before parsing rows with long public descriptions.
    # The source workbook uses a shared string dictionary for every project number.
    with zipfile.ZipFile(Path('.cache')/key) as z:
        strings=[''.join(e.itertext()) for e in etree.fromstring(z.read('xl/sharedStrings.xml'))]
        wanted={i for i,s in enumerate(strings) if s.startswith(prefix)}
        assert len(wanted)>0
        data=z.read('xl/worksheets/sheet1.xml')
    def convert(k,v):
        if not v:return ''
        if k in ('R','S','T','U'):
            return (date(1899,12,30)+timedelta(days=int(D(v)))).isoformat()
        if k in cols[8:]:return str(D(v).quantize(D('.01')))
        return v
    found=set()
    rows=data.split(b'<row ')[1:]
    assert len(rows)==int(re.search(rb'dimension ref="A1:AV(\d+)"',data)[1])
    for row in rows:
        number=int(re.match(rb'r="(\d+)"',row)[1])
        if number<=5:continue
        ix=re.search(rb'<c r="H\d+" [^>]*t="s"><v>(\d+)</v>',row)
        if not ix:continue
        if int(ix[1]) not in wanted:continue
        found.add(int(ix[1]))
        body=row[row.index(b'>')+1:row.index(b'</row>')]
        cells={}
        for el in etree.fromstring(b'<row>'+body+b'</row>'):
            c=el.get('r').removesuffix(str(number))
            val=el.findtext('v')
            if val and el.get('t')=='s':val=strings[int(val)]
            if c in cols:cells[c]=convert(c,val)
        assert cells['H'].startswith(prefix)
        yield number,tuple(cells.get(c,'') for c in cols)
    assert found==wanted

def projects(key,prefix=prefix):
    grouped=defaultdict(list)
    for n,item in subset(key,prefix):
        grouped[item[0]].append((n,item))
    for k,g in sorted(grouped.items()):
        assert len(set(it for n,it in g))==1,k
        indices=[n for n,it in g]
        assert indices==list(range(min(indices),max(indices)+1))
        item=g[0][1]
        assert D(item[9])==sum(map(D,item[10:13])),k
        yield [keys[key],min(indices),max(indices),len(g),*item]

if __name__=='__main__':
    data=[p for k in keys for p in projects(k)]
    with open('evidence/broadband-projects.csv','w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['snapshot','first_row','last_row','rows',*labels])
        writer.writerows(data)
    for stamp in keys.values():
        sub=[p for p in data if p[0]==stamp]
        print(stamp,len(sub),sum(p[3] for p in sub),Counter(p[6] for p in sub))
        print('planned end',Counter(p[9] for p in sub))
        for col in range(12,21):
            v=[D(p[col]) for p in sub if p[col]]
            print(labels[col-4],sum(v),len(v))
        print('unadjusted EU',sum(p[3]*D(p[14]) for p in sub))
# A blank entry requests a check. It conveys no information about compliance.
    from digital import save
    latest=[p for p in data if p[0]==max(keys.values())]
    save('kontrola-pripojeni',
         'projekt nazev kraje_NUTS3 datum_aktu plan_konce zpusobile_Kc EU_Kc rozhodnuti_verze zahajeni_sluzby predani_nabidky_RO zverejneni_nabidky odkaz pokryta_obydli_RCO41 aktivni_obydli_RCR53 obdobi_overeni vysledek_kontroly vlastnik_ukolu termin_kontroly',
         [[p[4],p[5],p[11],p[7],p[9],p[13],p[14]]+['']*11 for p in sorted(latest,key=lambda x:(x[9],x[4]))])
