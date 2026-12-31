"""Reproduce the published counts and the proposed capacity stress test."""
import csv
import sys
from pathlib import Path
from hashlib import sha256
from itertools import product

here = Path(__file__).resolve().parent
cache = here.parents[1] / '.cache'
def rows(name):
    with (here/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

turn = rows('turnover')
assert len(turn) == 9
for r,(n,gone) in zip(turn,[(85,30),(85,39),(69,15),(69,32),(79,30),(79,38),(79,41),(414,132),(414,140)]):
    assert [int(r[k]) for k in ('initial','missing','remaining')]==[n,gone,n-gone]
    assert r['pct']==f'{gone*100/n:.1f}'
    assert r['source']==('LTG26' if r['check']=='2026-04' else 'LTA1')
assert turn[5]['missing']==turn[6]['remaining']=='38'
def filled(options):
    return max(len(set(choice)-{0}) for choice in product(*[[0]+x for x in options]))
base=[[1,2,3]]*4
assert filled(base)==3 and filled(base[:3]+[[1,2,3,4]])==4
assert filled(base[:3]+[[1,2,4]])==4 and filled([[1,2]]*3+[[1,2,4]])==3
rates=rows('capacity')
assert len(rates)==3
for r,(reviews,groups) in zip(rates,[(150,1),(150,3),(200,25)]):
    hours=[reviews*4,15*4*2,320,groups*(384+48+32+96)]
    total=sum(hours)
    assert list(map(int,list(r.values())[1:]))==[reviews,15,groups,*hours,total,total*750,groups*384*750]
ramp=[8,24,40,56,72]
assert sum(ramp)==200 and all(n%8==0 for n in ramp)
assert sum(1040+560*(n//8) for n in ramp)*750==14_400_000
assert 24*3*1_600_000==115_200_000
sources=rows('readings')
assert len(sources)==len(set(r['url'] for r in sources))==25
if '--raw' in sys.argv:
    for r in sources:
        assert sha256((cache/r['id']).read_bytes()).hexdigest()==r['sha256']
    for key,terms in {
        'LTA1':['38 z původních 79','274 z původních 414'],
        'LTG26':['38 z 79','282 ze 414'],
        'LTG1':['190 appointments','177 were appointed'],
        'LTG12':['at least 16 moves','no clear Chief Executive succession strategy','potential successors for all public service Chief Executives'],
        'LTG31':['5.1.1','5.1.2','5.1.3','Delivery týmu k připomínkování','minimálně 6 měsíců'],
        'OFL195':['§ 78','Dnem 1. dubna 2027','lze vést do 31. března 2027']
    }.items():
        doc=' '.join((cache/(key+'.txt')).read_text().split())
        for s in terms:
            assert s in doc,(key,s)
guide=(here/'questions.md').read_text().split('## ')[1:9]
assert len(guide)==8
for part in guide:
    assert [line[:2] for line in part.splitlines()[1:] if line[:1].isdigit()]==[str(i)+'.' for i in range(1,9)]
print('Nine turnover rows, shared candidates, three resource cases and the five-year ramp checked.')
