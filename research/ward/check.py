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

with (here / 'regions.csv').open() as f:
    data = csv.reader(f)
    header = next(data)
    yr = [tuple(map(int, row)) for row in data]
assert [r[0] for r in yr] == list(range(2020, 2026))
assert [sum(q) for q in list(zip(*yr))[1:4]] == [2290, 554, 93]
assert sum(n - e - c for _, n, e, c, *_ in yr) == 1643
assert [r[-2] - r[-1] for r in yr] == [157, 72, 141, 84, 78, 46]
assert yr[-1][4] - yr[-1][5] == 91
assert 2 * (12 + 4 + 4) * 750 == 30000

if '--raw' in sys.argv:
    # Read only template labels. Do not copy any workbook rows into the evidence.
    with zipfile.ZipFile(cache / 'WCOMB2') as z:
        def xml(path):
            return ET.fromstring(z.read(path))
        names = [s.get('name') for s in xml('xl/workbook.xml').findall('.//{*}sheet')]
        text = [''.join(t.itertext()) for t in xml('xl/sharedStrings.xml').findall('{*}si')]
        for title in ('Evidence stížností 2024', 'Vzorový list'):
            sheet = xml(f'xl/worksheets/sheet{names.index(title)+1}.xml')
            labels = {c.get('r'): text[int(c.findtext('{*}v'))]
                      for c in sheet.findall(".//{*}row[@r='4']/{*}c") if c.get('t') == 's'}
            assert [labels[a] for a in ('B4', 'C4', 'S4', 'T4')] == [
                'Jméno', 'Příjmení', 'Odpovědná osoba', 'Splnění nápravného opatření']
    report = (cache / 'WCZF9.txt').read_text().split('\f')
    for r in yr:
        for i, p in enumerate([8, 8, 8, 10, 10, 11, 11], 1):
            assert str(r[i]) in report[p - 1].split(), (r, p)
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
        'WCX7P': ['nevyřešena pouze jedna významná otázka', 'od ledna 2027', 'v říjnu 2027'],
        'WCB16': ['stížnost jako důvodnou', 'ani počátek poporodní péče'],
        'WCOM2623': ['February 15, 2019', 'own initiative'],
        'WSSJ': ['hours rather than days', 'case note made the day after', 'I find that Rosli made up',
                 'did not have an honest belief', 'general damages of $20,000', 'an individual lapse', 'the battery apparently ran out'],
        'WSM1670': ['Auxiliary Police Officers on a 24/7 basis', '12 cases'],
        'WSM2635': ['six occasions', 'persons-in-custody at hospitals'],
        'WSM1650': ['course based on their vocation'],
        'WSM2889': ['More than 3,000', 'assessments and/or discussions', 'any formal diagnosis'],
        'WSM2000': ['hours rather than days', 'Clause 13 therefore amends'],
        'WSM2001': ['dedicated phone line', '24x7 stand-by', 'internal investigations'],
        'WSM2686': ['apprehensions under the MHCTA are distinct from arrests'],
        'WSM576': ['1 January 2025', 'need not be imminent'],
        'WSMHCA': ['only reasonably likely to occur', 'actual harm is not required', 'without delay'],
        'WSPFA': ['26F.—(1)', 'prescribed in the Police Regulations'],
        'WSIC': ['compliments or complaints'],
        'WSPFB': ['within three working days'],
        'WNTASR': ['het klachtrecht heeft geschonden', 'Dit klachtonderdeel acht de ombudsman daarom niet gegrond'],
        'WNTAS3': ['vakmanschap', 'teamchef en de medewerker'],
        'WNOM911': ['eerst bij hen een klacht indienen'],
        'WNB2': ['2151 klachten', '211 dossiers', 'leidinggevende is daarbij verantwoordelijk', 'leermomenten formulier'],
        'WNR2': ['niet in een kliniek of gevangenis', 'elf van de twaalf', 'ontbreekt vaak het mandaat'],
        'WCL290': ['161. V § 93', 'identifikační údaje stěžovatelů se v evidenci', 'dnem 1. ledna 2026'],
        'WCO15': ['přečte zapisující celý zápis', 'jmenný rejstřík', 'elektronicky e-mailem'],
        'WCO43': ['jmenován ředitelem FNOL', 'pouze v rámci Fakultní nemocnice Olomouc'],
        'WCOP2': ['by registered mail', 'cannot be used for complaints and applications', 'guaranteed electronic signature'],
        'WCOLP': ['ve lhůtě 60 dnů', 'aniž se k ní nejprve vyjádřil', 'do 120 dnů', '19. 1. 2026'],
        'WCZF9': ['3 správními orgány', 'v průměru do 46 dnů', 'Centrální seznam nezávislých odborníků'],
        'WCZF2': ['Proběhlo 8 rozhovorů', 'obava z následků'],
        'WCZF7': ['150 odpovědí', 'Disk/složka mimo'],
        'WCOMB1': ['Jméno a příjmení stěžovatele'],
        'WCPO': ['Zákrok, při kterém bylo použito', 'při použití pout podle § 54'],
        'WCMP': ['O každém použití donucovacích prostředků', 'vyrozumět nejbližší útvar policie'],
        'LTHOSP': ['pro každé pracoviště zdravotnického zařízení zvlášť', 'nejpozději do 60 dnů',
                   'zavést interní systém hodnocení kvality', 'pokud z tohoto zákona', '5 pracovních dnů', 'náhrada platu nebo mzdy',
                   '60 dnů ode dne doručení jejího vyřízení', 'lhůta pro vyřízení stížnosti podle bodu 2 nebo 3'],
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
print(len(refs), 'readings plus LTHOSP, SHNU, 2 histories and regional series checked.')
