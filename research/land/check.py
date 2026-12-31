"""Exercise the municipal lease and cross-ministry examples alongside the grant checks."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys

here = Path(__file__).resolve().parent
cache = here.parents[1] / '.cache'
runpy.run_path(str(here / 'check_tenure.py'))
all_rows = list(csv.DictReader((here / 'readings.csv').open()))
assert list(csv.DictReader((here / 'tenure.csv').open())) == all_rows[:31]
cases = {r['id']:r for r in all_rows[31:]}
known = {r['id']:r for r in csv.DictReader((here.parents[1] / 'evidence/sources.csv').open())}
known.update({r['id']:r for r in all_rows[:31]})
rulings = (here / 've-sporu.md').read_text()
tests = {
    'LXNS4316': ['1 As 98/2021-31', '1. 10. 2001', '12. 11. 2014', '10. 9. 2015', '5. 4. 2016', 'adresována otci', 'příslušný zápis', 'předběžný úsudek', 'kasační stížnost zamítl'],
    'LXNS3535': ['9 A 168/2012-85', 'města Kyjov', '50 % zjištěné plochy', 'přítomnosti vedoucího agentury', 'nikdy nenabyl právní moci'],
    'LXNS4111': ['3 As 90/2019-37', 'pouze podmíněně', 'Ministerstvem zahraničních věcí', 'zavádějící', 'jako činnost hlavní', 'věc vrátil žalovanému'],
    'LXNS4374': ['2 As 43/2021-92', 'Na Chobotě', '26. 7. 2017', 'přenos provozního rizika', 'pronájmu maloobchodní prodejny', 'kasační stížnost zamítl'],
    'HCZOB': ['propachtovat', 'nejméně 15 dnů před rozhodnutím', 'dobu kratší než 30 dnů', 'doložkou obcí opatřena'],
    'CZPROCED': ['Ve sporném řízení vychází správní orgán z důkazů', 'provést i důkazy jiné'],
    'HCZKS': ['celkový obrat dodavatele', 'příjem z plateb uhrazených uživateli', 'přenáší provozní riziko'],
    'LXAG': ['ustanovení § 141 odst. 4 správního řádu'],
}
assert len(cases)==4 and len(all_rows)==len({r['url'] for r in all_rows})==35
for key,fragments in tests.items():
    assert '['+key+']' in rulings
    if key in cases:
        assert fragments[0] in rulings and fragments[0] in cases[key]['title']
    if '--raw' in sys.argv:
        assert sha256((cache / key).read_bytes()).hexdigest()==(cases.get(key) or known[key])['sha256']
        doc = ' '.join((cache/(key+'.txt')).read_text().split())
        for s in fragments:
            assert s in doc, (key, s)
print('Four court records and links to the present statutes checked.')
