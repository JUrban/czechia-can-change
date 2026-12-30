"""Audit Cermat snapshots without pupil records. Derive a timetable and a capacity test."""
from collections import defaultdict, Counter
import csv, hashlib, json
from decimal import Decimal as D, ROUND_HALF_UP
from itertools import product
from pathlib import Path
from openpyxl import load_workbook
from school_first import pisa

def emit(name,head,rows):
    with open('evidence/school-'+name+'.csv','w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(head.split())
        out.writerows(rows)

def sheet(key):
    with Path('.cache',key).open('rb') as f:
        ws=load_workbook(f,read_only=True,data_only=True).worksheets[0]
        it=ws.values
        heads=next(it)
        assert heads[0]=='ID_SOF' and heads[31]=='KAPACITA'
        return list(it)

def records(n):
    def get(label):return sheet('EDCZ'+label+str(n))
    capacity=get('CAP')
    earlier=get('APP')
    results=get('RES')
    cap={r[0]:r[31] for r in capacity if r[31]!=None}
    assert len(cap)==sum(r[31]!=None for r in capacity)
    assert all(r[0] in cap for r in capacity)
    pre={r[0]:r for r in earlier}
    data={r[0]:r for r in results}
    assert set(cap)==set(data)==set(pre)
    assert len(earlier)==len(pre)==len(results)
    for k,r in sorted(data.items()):
        p=pre[k]
        assert p[31]==r[31]==cap[k] and r[2:4]==(2026,n)
        assert all(r[i]==p[i] for i in [10,16,18,21,24,27,29])
        select=int(r[27]=='den' and r[29]=='ne' and r[21]!='NAS')
        if r[33]!=None:
            assert sum(r[35:40])==r[33] and sum(r[40:45])==r[34]
            assert all(0<=a<=b for a,b in zip(r[40:45],r[35:40]))
            check=sum(r[-4:])+r[34]-r[33]
        else:
            assert all(x==None for x in r[33:45]+r[87:91])
            check=None
        yield [n,k,r[5],r[6],r[8],r[10],r[11],r[12],r[14],r[15],r[16],r[17],r[18],r[21],r[22],
               r[24],r[25],(r[26] or '').strip(),r[27],r[29],select,r[31],p[33],p[34],r[33],r[35],r[34],r[40],check]

headers='round id_sof redizo school town area region district orp orp_name founder_code founder grade route type kkov subject focus form shortened sample places early_apps early_first apps first admitted first_admitted residual'

def numbers(values):
    out=Counter()
    for r in values:
        out.update(programmes=1,places=r['places'])
        if r['apps']==None:
            out.update(blank=1,unobserved=r['places'])
            continue
        diff=r['first']-r['places']
        out.update(observed=r['places'],apps=r['apps'],first=r['first'],admitted=r['admitted'],
                   first_admitted=r['first_admitted'],excess=max(0,diff),spare=max(0,-diff),
                   under=max(0,r['places']-r['admitted']),over=max(0,r['admitted']-r['places']),
                   flags=int(r['residual']!=0),residual=r['residual'])
    assert out['first']-out['observed']==out['excess']-out['spare']
    return out

measures='programmes places blank unobserved observed apps first admitted first_admitted excess spare under over flags residual'
def panels(data):
    for d,keys in [('routes','round grade route'),('regions','round area grade route'),
                   ('owners','round area founder_code grade route'),('orp','round area orp grade route')]:
        buckets=defaultdict(list)
        for r in data:
            if r['sample']:
                buckets[tuple(r[k] for k in keys.split())].append(r)
        output=[]
        for key,records in sorted(buckets.items()):
            v=numbers(records)
            output.append([*key]+[v[k]for k in measures.split()])
        emit(d,keys+' '+measures,output)

def history():
    # Keep route, region and legal sector consistent. Do not follow applicants across rounds.
    for year,key in [(2024,'EDCZ24'),(2025,'EDCZ25'),(2026,'EDCZRES1')]:
        buckets=defaultdict(list)
        for r in sheet(key):
            assert r[2:4]==(year,1)
            if r[27]!='den' or r[29]!='ne' or r[21]=='NAS': continue
            values=dict(places=r[31],apps=r[33],first=r[35],admitted=r[34],first_admitted=r[40],residual=0)
            for area in ('CZ',r[10]):
                for sector in ('all',r[17]):
                    buckets[area,sector,r[18],r[21]].append(values)
        for k,records in sorted(buckets.items()):
            v=numbers(records)
            yield [year,*k]+[v[z] for z in measures.split()[:-2]]

def pressure(data):
    # Fixed first priorities. Treat all programmes within the same pool as substitutes.
    for n,route in product((1,2),('GY8','GY6','GY4','LYC','SOS','SOU','SOU_VL','SOUbezVL')):
        sub=[r for r in data if r['round']==n and r['sample'] and r['route']==route and r['apps']!=None]
        for geo in ('id_sof','orp','district','area','national'):
            for separate in [0,1]:
                grouped=defaultdict(int)
                for r in sub:
                    grouped[r.get(geo),r['founder'] if separate else 'all']+=r['first']-r['places']
                excess=sum(max(x,0) for x in grouped.values())
                spare=sum(max(-x,0) for x in grouped.values())
                yield [n,route,geo,separate,len(grouped),excess,spare]

def crown(x):return int(x.quantize(D('1'),rounding=ROUND_HALF_UP))
def costs():
    # 2025 annual salary, ordinary employer contributions. No wage or pupil forecasts.
    for name,pay,load in [('maths',55280,22),('class',58434,21)]:
        for base,uplift in product(([1,2,4] if name=='maths' else [30,32,34]),[0,10,20]):
            for margin in ([0,20,40] if name=='maths' else [0,25,50]):
                full=D(pay)*12*D('1.338')*(100+uplift)/100
                hours=D(base)*(100+margin)/100
                fte=hours/load
                wage=fte*full
                if name=='maths':
                    for schools in [1,10,20,40]:
                        fixed=240000
                        local=20000*schools
                        yield [name,pay,load,base,uplift,margin,schools,1,str(round(fte*schools,4)),crown(wage*schools),local,fixed,crown(wage*schools+fixed+local)]
                else:
                    for year in range(1,5):
                        yield [name,pay,load,base,uplift,margin,1,year,str(round(fte*year,4)),crown(wage*year),'','','']

if __name__=='__main__':
    for s in csv.DictReader(open('evidence/sources.csv')):
        if s['id'].startswith('ED'):
            assert hashlib.sha256(Path('.cache',s['id']).read_bytes()).hexdigest()==s['sha256']
    raw=[r for n in (1,2) for r in records(n)]
    emit('choices',headers,raw)
    ds=[dict(zip(headers.split(),r,strict=True))for r in raw]
    panels(ds)
    emit('trend','year area sector grade route '+' '.join(measures.split()[:-2]),history())
    emit('pools','round route geography by_founder pools excess spare',pressure(ds))
    emit('staff','test monthly_pay weekly_load periods pay_increase_pct extra_pct schools year fte payroll local shared trial_total',costs())
    emit('pisa25',Path('research/schools/pisa25.csv').read_text().splitlines()[0].replace(',',' '),pisa())
