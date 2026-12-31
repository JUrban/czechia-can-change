"""Check source identity and identifiable statements, not posting outcomes."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
cache = here.parents[1] / '.cache'
refs = list(csv.DictReader((here / 'readings.csv').open()))
old = {r['id']: r for r in csv.DictReader((here.parents[1] / 'evidence/sources.csv').open())}
notes = '\n'.join(p.read_text() for p in sorted(here.glob('*.md')))
assert len(refs) == len({r['url'] for r in refs}) == len({r['id'] for r in refs})
for r in refs + [old[k] for k in ('CZP', 'OFL197', 'TZH', 'CZPROCED')]:
    k = r['id']
    assert re.search(r'\b' + k + r'\b', notes), k
    assert re.fullmatch('[a-f0-9]{64}', r['sha256']) and r['url'].startswith('https://')
    if k in old:
        assert old[k]['sha256'] == r['sha256']
    if '--raw' in sys.argv:
        assert sha256((cache / k).read_bytes()).hexdigest() == r['sha256'], k

if '--raw' in sys.argv:
    tests = {
        'HCO419': ['stížnost shledal důvodnou', 'průkaz opět odmítli vydat', 'K tomu došlo v červenci'],
        'HCO87': ['čtyřech a půl měsících', 'zhruba čtvrt roku'],
        'HCO1522': ['VOP 3132/2007', 'Ani po pěti měsících', 'v prosinci'],
        'CZPROCED': ['neposkytuje-li tento zákon jiný prostředek ochrany', 'bezodkladně učinit nezbytná opatření k nápravě'],
        'HC3299': ['ve lhůtě 120 dnů', 'pro nově narozeného občana nemusí obsahovat rodné číslo',
                    'za účelem vydání cestovního průkazu', 'v případě vydání cestovního průkazu pro návrat občana nově narozeného v cizině',
                    'Při vydání prvního cestovního pasu', 'vzniknou-li důvodné pochybnosti'],
        'HCM414': ['100. V § 43 se za odstavec 1', 'dnem 1. ledna 2024 s výjimkou'],
        'HCMAT': ['ke dni podání žádosti o zápis do zvláštní matriky mladší 1 roku', 'i přímo zvláštní matrice'],
        'HCOBD': ['Dítě nabývá státní občanství České republiky narozením', 'osvědčením ne starším 1 roku'],
        'HCTR': ['sídlo zvláštní matriky12a) v případě, že se narodil v cizině', 'rozhodl ukončit trvalý pobyt'],
        'HCK3': ['v žádném případě', 'bez řádného prověření naléhavosti'],
        'HCK8': ['Není možné žádat o oba doklady zároveň', 'trvat až 5 měsíců', 'nejdříve na MČ Praha 1'],
        'HCFO': ['mladší 1 roku', 'matky/otce dítěte', 'KE DNI NAROZENÍ DÍTĚTE'],
        'HCK2': ['6-8 týdnů', '4 měsíce'],
        'HCBER2': ['není třeba vyřizovat', 'mladší jednoho roku'],
        'HCOTT2': ['či vyplněné žádosti a dotazníku', 'mladší 1 roku'],
        'HCSGP2': ['Od 1. listopadu 2026', 'delší čekací lhůty na termín'],
        'HCSGP3': ['rodný list v případě nově narozených občanů do 1 roku věku', 'český rodný list s uvedeným rodným číslem'],
        'HC10': ['očekává v roce 2027', 'Jazykový audit', 'Psychologické posouzení'],
        'HC21': ['2. února 2026', 'kteří jsou zařazeni jako koncipienti', 'Jaroslava Šedivého'],
        'HC12': ['Sedm nových juniorních diplomatů', '11. srpna 2026', 'simulačních cvičení'],
        'HC16': ['kariérního systému zahraniční služby a střídání', 'na návrh vlády prezident republiky', 'posouzením není ministr vázán',
                 'až 10 pracovních dní před datem střídání zaměstnance',
                 'není státní zaměstnanec nebo zaměstnanec vyslaný podle odstavce 1 zařazený',
                 'přísluší plat jako při zařazení', 'nejdéle na dobu 1 roku'],
        'HC33': ['minimálně 20 stran', 'seznamu 45 zkušebních otázek', 'alespoň u 2 ze 3'],
        'CZP': ['pověřuje a odvolává vedoucí zastupitelských misí', 'spolupodpis předsedy vlády'],
        'OFL197': ['44. V § 37 odst. 1', '45. V § 37 odst. 2', 'dnem 1. listopadu 2026'],
        'HND195': ['in 2026 alleen intern te werven', 'In september 2027', 'opleiding van 8 weken',
                   'Na de basisopleiding werk je 3 jaar', 'feedback vanuit Clingendael'],
        'HND197': ['op de terugkomdagen ervaringen te delen'],
        'HSD3': ['first overseas posting', 'coach and mentor junior officers', 'Deputy Chiefs of Mission',
                 'administrative and financial management'],
        'HSD81': ['Johor Bahru', 'flying to Bali', 'Crisis Response Team'],
        'HNOEF': ['Snelle rotaties en', 'op sleutelposities tegelijkertijd wisselen'],
        'HNL5': ['vier medewerkers nauw betrokken', 'een keer (in 2019)', 'Onduidelijk is of hierop een actief beleid is gevoerd',
                 'zeer beperkt resultaat', 'monitoren van de gemaakte afspraken'],
    }
    for k, strings in tests.items():
        doc = ' '.join((cache / (k + '.txt')).read_text().split())
        for s in strings:
            assert s in doc, (k, s)
print(len(refs), 'readings plus four existing references checked.')
