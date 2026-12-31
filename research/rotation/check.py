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
notes = (here / 'README.md').read_text()
assert len(refs) == len({r['url'] for r in refs}) == len({r['id'] for r in refs})
for r in refs + [old[k] for k in ('CZP', 'OFL197', 'TZH')]:
    k = r['id']
    assert re.search(r'\b' + k + r'\b', notes), k
    assert re.fullmatch('[a-f0-9]{64}', r['sha256']) and r['url'].startswith('https://')
    if k in old:
        assert old[k]['sha256'] == r['sha256']
    if '--raw' in sys.argv:
        assert sha256((cache / k).read_bytes()).hexdigest() == r['sha256'], k

if '--raw' in sys.argv:
    tests = {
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
print(len(refs), 'readings plus three existing references checked.')
