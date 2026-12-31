"""Verify published rules and fictional examples in the land-tenure investigation."""
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
cache = here.parents[1] / '.cache'
refs = list(csv.DictReader((here / 'tenure.csv').open()))
notes = '\n'.join((here / n).read_text() for n in ('mez.md', 'comparison.md'))
assert len(refs)==len({r['id'] for r in refs})==len({r['url'] for r in refs})==31
for r in refs:
    k = r['id']
    assert re.search(r'\b'+k+r'\b', notes), k
    assert r['url'].startswith('https://') and re.fullmatch('[a-f0-9]{64}', r['sha256'])
    if '--raw' in sys.argv:
        assert sha256((cache/k).read_bytes()).hexdigest()==r['sha256'],k

assert D("0.14")*10000/2==700
assert 198270-163860==34410
assert 180000-165000==15000 and 180000-20000==160000
assert 2*(2*3+2)+2*2+4==24 and 24*750==18000
assert [(D('0.14')*D(rate)).quantize(D('0.01')) for rate in ('10558.08','37882.00')]==[D('1478.13'),D('5303.48')]

def proceed(scores):
    """Only the points filter, before budget ranking or resolving ties."""
    assert len(scores)==3 and all(isinstance(s,int) and 0<=s<=3 for s in scores)
    return sum(scores)>=5 and min(scores)>0

cases = [(2,1,1),(2,2,1),(3,1,1),(3,0,3)]
assert [proceed(s) for s in cases]==[False,True,True,False]
assert [sum(s) for s in cases]==[4,5,5,6]
triples=list(product(range(4),repeat=3))
accepted=[s for s in triples if proceed(s)]
assert len(accepted)==23
assert max(sum(s) for s in accepted if s[2]==1)==7
assert [min(q for q,l,k in accepted if l==loc and k==1) for loc in (1,2,3)]==[3,2,1]
assert sum(1 for s in triples if sum(s)==6 and not proceed(s))==3

if '--raw' in sys.argv:
    def get(key):
        return ' '.join((cache/(key+'.txt')).read_text().split())
    tests={
        'LXPR3':['1 408 m2','198 270 Kč','163 860 Kč','podzim 2025','minimálně 10 let'],
        'LXPR2':['183 558 Kč','5,5 ha','dlouhodobou absenci managementu'],
        'LXCC':['§ 2334','bez propachtovatelova předchozího souhlasu','§ 2347','dvanáctiměsíční','§ 2220'],
        'LXAG':['§ 3g Aktualizace evidence půdy','Podaná námitka nemá odkladný účinek','podnět vlastník pozemku'],
        'AG8324B':['0,01 hektaru','0,005 hektaru','fyzicky v krajině založen po 1. lednu 2025','50 % výměry orné půdy'],
        'AG8324D':['30. září','orná půda nebo trvalý travní porost','prémiovou celofaremní ekoplatbu'],
        'AGMFIELD':['chybějícího právního důvodu','alespoň 1 den a alespoň z 50 %','součet výměr všech druhů KP'],
        'AGCAP26':['Vytváření nových krajinných prvků 10 558,08','Údržba krajinných prvků 37 882,00'],
        'LXMB':['Stav: připravuje se','12. 1. – 16. 2. 2027'],
        'LXMC':['Tvorba krajinných prvků není'],
        'LXM0':['16. 2. 2027, 23:59 h','5 kalendářních dní','e-mailem s elektronickým podpisem',
                'V případě rovnosti bodového hodnocení','delegovaný zástupce','alespoň 1 bodu',
                'maximální počet bodů je 9 bodů','převažující plochy','Péče o registrované VKP a prvky ÚSES',
                '5. 10. 2027','do 10 dnů od doručení výzvy','minimálně deseti let','90 dnů od data','do 60 dnů ode dne','přes účet krajského úřadu','pouze jednu žádost o platbu','Podpora je poskytována formou ex post'],
        'LXM3':['zvolení této možnosti budete přesměrováni','osobně nebo poštou','nutné opravenou žádost podávat'],
        'LXM5':['Kategorie udržitelnosti','Doba udržitelnosti v letech','LE14','výměna kůlů. 5 NE','PD01 Budky','udržovány, aby plnily svůj účel. 5 ANO'],
        'LXNGK':['5 grondkamers','zelfstandig bestuursorgaan'],
        'LXNW':['schriftelijke toestemming','geen belangrijke bezwaren'],
        'LXNT':['Machtigingsverzoek (art. 7:348 lid 2 en 354 lid 3 BW) € '+n for n in ('337','328')],
        'LXNA':['binnen 21 dagen','binnen één maand','€ 152','3 rechters en 2 deskundigen'],
        'LXNCG':['GP 11.706','72.68.71 ha','28.05.74 ha','GP 11.579','niet-ontvankelijkverklaring'],
        'LXNF':['15 mei 2026','18 mei 2026'],
        'LXNGL':['niet vanzelf opgenomen','geen melding in de Gecombineerde opgave','afgelopen 3 jaren'],
        'LXSP7':['September 2020','1,600 tonnes'],
        'LXSP8':['16 Multi-Storey','two additional terms of three years each'],
        'LXSP5':['Only 7','less than 1% of local production','no plans to launch'],
        'AGSL':['from three to five years','from five to eight years','1:1 tonnage basis'],
        'AGSL2':['Track record (20%) Production capability (60%) Business sustainability (20%)'],
        'LXS3':['17,912.0 Fixed Price 20','17,762.9'],
        'LXS1':['six proposals from five tenderers','No award was made','Rong Fong Holdings'],
        'LXS2':['Rong Fong Holding Pte Ltd','2nd Selection: ST28I'],
        'LXSP9':['additional points','44 and 20 FairPrice outlets'],
        'LXSP10':['13 January 2026','Alternative protein is also excluded','20% of our local consumption','30% of our local consumption of eggs'],
    }
    assert set(tests)=={r['id'] for r in refs}-{'LXS5'}  # image, transcribed by inspection
    for key,fragments in tests.items():
        doc=get(key)
        for frag in fragments:
            assert frag in doc,(key,frag)
    lines=get('LXS2')
    assert lines.count('ST28I')==lines.count('$409,000')==5
    assert lines.count('LCK218')==lines.count('$408,000')==1
print('31 land records, all 64 score triples, two area payments and the project difference checked.')
