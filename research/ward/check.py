"""Reconcile SHNU 2025 slides. Source checking is optional for offline builds."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

here = Path(__file__).resolve().parent
cache = here.parents[1] / '.cache'
refs = list(csv.DictReader((here / 'readings.csv').open()))
old = {r['id']: r for r in csv.DictReader((here.parents[1] / 'evidence/sources.csv').open())}
notes = '\n'.join(p.read_text() for p in sorted(here.glob('*.md')))
assert len(refs) == len({r['url'] for r in refs}) == len({r['id'] for r in refs})
for r in [*refs, old["LTHOSP"]]:
    k = r['id']
    assert re.search(r'\b' + k + r'\b', notes), k
    assert re.fullmatch('[a-f0-9]{64}', r['sha256']) and r['url'].startswith('https://')
    if k in old:
        assert old[k]['sha256'] == r['sha256']
    if '--raw' in sys.argv:
        assert sha256((cache / k).read_bytes()).hexdigest() == r['sha256'], k

with (here / 'shnu2025.csv').open() as f:
    data = csv.reader(f)
    fields = next(data)[1:]
    table = {k: list(map(int, row)) for k, *row in data}
assert list(table) == [*'ABSPNLK', 'Total']
assert fields == ['providers', 'monitoring_behaviour', 'behaviour', 'internal',
                  'internal_force', 'external', 'external_coercion']
for n, m, b, i, f, x, c in table.values():
    assert 0 <= m <= n and 0 <= f <= i <= b and 0 <= c <= x <= b
assert [sum(row) for row in zip(*list(table.values())[:-1])] == table['Total']
assert table['Total'] == [398, 247, 16559, 3140, 715, 879, 90]
assert table['P'] == [26, 21, 2796, 3, 2, 6, 0]
assert table['Total'][3] + table['Total'][5] == 4019
assert [round(100 * table[k][-1] / table[k][-2], 1)
        for k in ['A', 'B', 'Total']] == [2.9, 27.0, 10.2]

# Two different histories, the same five fields. Each tuple represents a
# separate behaviour report (internal, internal force, external, coercion).
def project(history):
    return [len(history), *map(sum, zip(*history))]

joint = [(1, 1, 1, 1), (0, 0, 0, 0)]
apart = [(1, 1, 0, 0), (0, 0, 1, 1)]
assert project(joint) == project(apart) == [2, 1, 1, 1, 1]
assert [sum(any(row) for row in h) for h in (joint, apart)] == [1, 2]

if '--raw' in sys.argv:
    def get(k):
        if zipfile.is_zipfile(cache / k):
            with zipfile.ZipFile(cache / k) as z:
                xml = ET.fromstring(z.read('word/document.xml'))
                paras = [''.join(p.itertext()) for p in xml.findall('.//{*}p')]
                # Word can split a word across runs with different formatting.
                return ' '.join(' '.join(paras).split())
        return ' '.join((cache / (k + '.txt')).read_text().split())

    pages = (cache / 'WCSNU11.txt').read_text().split('\f')
    p = ' '.join(pages[30].split())
    assert 'NU Chování osob za rok 2025' in p
    for j in [2, 3, 4, 5, 6]:
        line = ' '.join(f'{r[j]:,}'.replace(',', ' ') for r in table.values())
        assert line in p, (fields[j], line)
    assert ' '.join(f'{m}/{n}' for n, m, *_ in table.values()) in p
    assert 'specializované nemocnice / centra" (n = 8)' in ' '.join(pages[31].split()).lower()
    assert table['S'][-2] == 9
    tests = {
        'WCPO': ['Zákrok, při kterém bylo použito', 'při použití pout podle § 54'],
        'WCMP': ['O každém použití donucovacích prostředků', 'vyrozumět nejbližší útvar policie'],
        'LTHOSP': ['pro každé pracoviště zdravotnického zařízení zvlášť', 'nejpozději do 60 dnů',
                   'zavést interní systém hodnocení kvality', 'pokud z tohoto zákona'],
        'WCENG': ['by five votes to two', 'unanimously, that there has been a violation',
                  'twenty days and one month', 'the information exchanged between the police officers'],
        'WCDEC': ['26074/18', '123. Soud nejprve'],
        'WC26K': ['poprvé za rok 2026'],
        'WC25P': ['carried out for the first time in May 2027'],
        'WC26P': ['published for the first time in May 2027', 'only one significant issue unresolved',
                  '33 persons from 18 hospitals', 'conducted one investigation'],
        'WC26C': ['poprvé publikován v květnu 2027', 'v roce 2026'],
        'WCSNU16': ['26074/18', 'počtu zásahů interní'],
        'WCSNU14': ['1. 3. 2026', '30. 4. 2026', 'bezpečnostních složek (interních/externích)'],
        'WCSNU7': ['26. 10. 2026', 'finančních částek'],
        'WCSNU12': ['První celonárodní sběr dat rozšířeného sledování'],
        'WCNU4': ['Každé přivolání bezpečnostních složek musí být zapsáno'],
    }
    for k in ['WCL25', 'WCL26']:
        tests[k] = ['z toho počet případů použití donucovacích prostředků 42']
        tests[k + 'H'] = ['obecní policie', 'není určující, o jaký konkrétní',
                          'vyplní hodnota 0']
    assert 'bezpečnostních sborů' not in get('WCL24')
    for k, fragments in tests.items():
        doc = get(k)
        for fragment in fragments:
            assert fragment in doc, (k, fragment)
print(len(refs), 'readings, 7 provider groups, 7 column totals and 2 contrasting histories checked.')
