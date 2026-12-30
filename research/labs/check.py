"""From repo root: python3 research/labs/check.py [--manifest | --raw].

--manifest prints the URL list for tools/collect.py to standard output.
--raw needs the original inputs and text files in .cache from that collection.
The checks below do not verify payroll, actual attendance or individual entitlements.
"""
from pathlib import Path
import csv, hashlib, re, sys

base=Path(__file__).parent
records=list(csv.DictReader((base/'readings.csv').open()))
keys={r['id'] for r in records}
assert len(keys)==len(records)
if '--manifest' in sys.argv:
    for r in records:
        print(r['id'],r['url'])
    sys.exit()

text=' '.join(p.read_text() for p in base.glob('*.md'))
assert all(re.search(r'\b'+k+r'\b',text) for k in keys)
if '--raw' in sys.argv:
    for r in records:
        p=Path('.cache')/r['id']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],r['id']
    def norm(k):
        return ' '.join(Path('.cache/'+k+'.txt').read_text().split())
    grants=norm('LABR21')
    def team(reference):
        row=grants.split('MUNI/33/'+reference+' ',1)[1]
        chunk=row.split('Složení studentského řešitelského týmu ',1)[1]
        members,results=chunk.split(' Hodnocení projektu ',1)
        assert results.startswith('Projekt splněn ')
        return set(s.strip() for s in members.split(','))
    a,b=team('1863/2024'),team('0038/2026')
    assert (len(a),len(b),len(a&b))==(3,3,2)
    assert 'MUNI/33/0025/2026' not in grants and 'MUNI/33/0025/2026' in norm('LARA9')
    assert 'MUNI/33/0038/2026' in norm('LARA7') and 'MUNI/33/1863/2024' in norm('LARA8')
    assert '2026 leden 22 400' in norm('TXMIN') and '2027 leden 24 900' in norm('TXMIN')
    assert all(t in norm('LMUFC') for t in ('19 880 Kč','26 880 Kč','10 500 Kč','33 880 Kč','48 % a 32 %'))
    assert all(t in norm('LMUF') for t in ('CZK 19,880','CZK 18,000 basic doctoral scholarship','CZK 33,880'))
    assert 'minimum GPA of 3.8' in norm('LAUG2')
    assert 'CP2107' in norm('LAUG54')
    assert 'at least once every two years' in norm('LAIPA1')

def reference(wage):
    return ((wage*12+99)//100)*10
assert reference(22400)==26880 and reference(24900)==29880
assert 19880+10500*2//3==26880 and 19880+10500==30380
assert 18000+7000+7000==32000 and 33880-32000==1880
assert 6*10500==63000
def supplements(faculty_pct):
    return tuple(7000*faculty_pct*weight//(100*50) for weight in [30,20])
assert supplements(100)==(4200,2800)
assert supplements(80)==(3360,2240)
assert sum(supplements(100))-sum(supplements(80))==1400
print(len(records),'source entries, two dated floors, two salary examples and four publication shares checked.')
