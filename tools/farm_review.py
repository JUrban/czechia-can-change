"""First review of farm structure, comparative payments and land pressure."""
from decimal import Decimal as D
from pathlib import Path
import csv, hashlib, json
from itertools import product

cache=Path('.cache')
target=Path('research/land')

def write(name,header,rows):
    with (target/(name+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def sources():
    for k in ['AGE00','AGE03','AGE09','AGSN','AGBV','AGCP','AGNP','AGCRF','AGNR25','AGSG','AGS25','AGSFO1']:
        meta=json.loads((cache/(k+'.meta')).read_bytes())
        assert meta['sha256']==hashlib.sha256((cache/k).read_bytes()).hexdigest()
        yield [k,meta['date'],meta['url'],meta['sha256']]

def extract(k,coords):
    d=json.loads((cache/k).read_bytes(),parse_float=D)
    dims=d['id']
    ix={t:d['dimension'][t]['category']['index'] for t in dims}
    assert set(coords)==set(dims)
    for labels in product(*(coords[t] or sorted(ix[t],key=ix[t].get) for t in dims)):
        i=0
        for label,t,n in zip(labels,dims,d['size'],strict=True):
            i=i*n+ix[t][label]
        v=d['value'].get(str(i),'')
        f=d.get('status',{}).get(str(i),'')
        yield [k,*labels,v,f,i]

def eurostat():
    geo=['CZ','NL','EU27_2020']
    sizes=list(extract('AGE00',dict(freq=[],statinfo=['TOTAL'],crops=['UAA'],farmtype=['TOTAL'],so_eur=['TOTAL'],uaarea=[],unit=[],geo=geo,time=[])))
    assert len(sizes)==180
    write('sizes','key freq statinfo crops farmtype so_eur uaarea unit geo year value flag offset',sizes)
    cells={(g,u,b):D(v) for _,_,_,_,_,_,b,u,g,y,v,_,_ in sizes if y=='2023' and v!=''}
    ratios=[]
    for g in ['CZ','NL']:
        a,b,c,d=[cells[g,u,z] for u in ['HA','HLD'] for z in ['TOTAL','HA_GE100']]
        ratios.append([g,a,b,round(100*b/a,2),c,d,round(100*d/c,2)])
    write('structure','country ha ha_ge100 area_pct holdings_with_uaa holdings_ge100 holdings_pct',ratios)
    nutrients=list(extract('AGE03',dict(freq=[],nutrient=[],indic_ag=['BAL_UAA','INP_UAA','OUT_UAA'],geo=geo,time=[])))
    write('balance','key freq nutrient series geo year value flag offset',nutrients)
    vals={(g,n,k,y):D(v) for _,_,n,k,g,y,v,_,_ in nutrients if v!=''}
    checks=0
    for g,n,y in product(geo,['N','P'],map(str,range(2010,2024))):
        b,i,o=(vals.get((g,n,k,y)) for k in ['BAL_UAA','INP_UAA','OUT_UAA'])
        if None not in [b,i,o]:
            assert abs(i-o-b)<=D('.2'),(g,n,y,b,i,o)
            checks+=1
    print('Nutrient mass-balance checks',checks)
    birds=list(extract('AGE09',dict(freq=[],unit=[],geo=['CZ','NL'],time=[])))
    write('birds','key freq unit geo year value flag offset',birds)

def support():
    # Fiscal 2025, gross realised spending and output. Czech pp. 39–40 and Dutch pp. 49–50.
    costs=[['AGCRF','CZ','01.21.01','BISS',35176463830,25395178114,7219,7248],
           ['AGCRF','CZ','03.29.01','CRISS',13153650070,18801540924,14294,15390],
           ['AGNR25','NL','I.21.E.01','BISS',18057571036,36209727157,20052,19705],
           ['AGNR25','NL','I.29.E.01','CRISS',10931210863,5797142150,5303,5100]]
    out=[]
    for key,country,code,name,h,e,a,b in costs:
        ha,euros=D(h)/10000,D(e)/100
        assert round(euros/ha,2)==D(a)/100
        out.append([key,country,code,name,ha,euros,D(a)/100,D(b)/100])
    write('income','key country code measure hectares realised_gross_eur realised_eur_ha reference_eur_ha',out)
    r6=[['AGCRF','29–30','table',32617,23322,14258,13986],
        ['AGCRF','14','discussion',35394,25304,14258,13986],
        ['AGCRF','29','annotation',35394,25304,14300,13988],
        ['AGNR25','37–38','table',31767,31345,10436,10135]]
    ratios=[]
    for key,pp,part,s,a,p,r in r6:
        ratio=round(D(100)*s/a,2)
        assert abs(ratio-D(r)/100)<=D('.02')
        ratios.append([key,pp,part,D(s)/100,D(a)/100,D(p)/100,D(r)/100,ratio])
    write('r6','key pages field below_average_eur_ha all_eur_ha planned_pct reported_pct recomputed_pct',ratios)

if __name__=='__main__':
    write('reviewed','key retrieved url sha256',sources())
    eurostat()
    support()
