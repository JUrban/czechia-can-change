"""Verify the paired notices and the arithmetic. No eligibility decisions."""
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
cache = here.parents[1] / '.cache'


def load(name):
    with (here / name).open(encoding='utf-8') as f:
        return {r['id']: r for r in csv.DictReader(f)}


def examine():
    with (here / 'readings.csv').open(encoding='utf-8') as f:
        sources = list(csv.DictReader(f))
    assert len({r['id'] for r in sources}) == len({r['url'] for r in sources}) == len(sources)
    notes = '\n'.join(f.read_text() for f in here.glob('*.md'))
    for row in sources:
        k = row['id']
        assert row['url'].startswith('https://') and re.fullmatch('[a-f0-9]{64}', row['sha256'])
        assert re.search(r'\b' + k + r'\b', notes), k
        if '--raw' in sys.argv:
            assert sha256((cache / k).read_bytes()).hexdigest() == row['sha256'], k
    return len(sources)


def full_price_share(fee, left, general=True):
    assert 0 <= left <= 35000 and fee > 0
    award = min(left, fee * Fraction(7673 if general else 10000, 10000))
    return award, fee - award


def ordinary(total, attended):
    assert 0 <= attended <= total and total > 0
    return attended >= 40 and 5 * attended >= 4 * total


def exceptional(award, total, attended, accepted):
    # The caller assumes the special route applies. None means below its
    # attendance threshold. Neither result determines the private balance.
    assert 0 <= attended and 0 <= accepted and attended + accepted <= total and total > 0
    if 5 * (attended + accepted) >= 4 * total:
        return award * Fraction(attended + accepted, total)


def text(k):
    return ' '.join((cache / (k + '.txt')).read_text().split())


def paired_text(terms):
    for k in ('QC435P', 'QC435'):
        law = text(k).split('c) vážnými důvody důvody spočívající v', 1)[1].split('d) soustavnou', 1)[0]
        assert re.findall(r'(?<!\S)([1-9])\. ', law) == list('1234567')
        assert '6. zdravotních důvodech' in law
    for k, row in terms.items():
        t = text(k)
        a = re.search(r'(\d+)\. Poměrná část Příspěvku bude poskytnuta.*?s výjimkou bodu (\d+)\. a (\d+)\.', t)
        assert a and a[1] == row['absence_clause'] and '+'.join(a.groups()[1:]) == row['excluded_points'], k
        c = re.search(r'(\d+)\. Rozdíl mezi .*?poměrnou částí Příspěvku stanovenou podle (.*?), může', t)
        assert c and c[1] == row['partial_charge_clause'], k
        assert '+'.join(re.findall(r'\d+', c[2])) == row['charge_cross_refs'], k
        assert 'nejméně 40 hodin výuky' in t and re.search(r'80 ?% hodin výuky', t)
        if row['provider_refund_clause']:
            assert '38. že v případě, že účastník kurzu neabsolvoval část nebo celý kurz' in t
    assert 'nebude po účastníkovi kurzu vyžadovat úhradu' in text('QCD4')
    assert 'vrátí účastníkovi kurzu poměrnou část' in text('QCD2')


def peer_checks():
    from xml.etree import ElementTree
    from zipfile import ZipFile
    with (here.parents[1] / 'evidence/sources.csv').open() as f:
        audit = next(row for row in csv.DictReader(f) if row['id'] == 'DEAGO')
    assert sha256((cache / 'DEAGO').read_bytes()).hexdigest() == audit['sha256']
    passages = {
        'QCH25R': ['seznámili s aplikací Auris One', 'významně ulehčuje administrativu', 'otevření paliativní ambulance'],
        'QCH16': ['absolventkám kurzu', 'Auris One', 'novou paní doktorku a zdravotní sestřičku'],
        'QCC162': ['z 15 na 6 minut', '2–3 hodiny týdně', '80 % záznamů'],
        'QCAEU': ['27 July 2026', 'does not require providers or deployers to guarantee'],
        'CZLAB': ['prohloubení kvalifikace se považuje za výkon práce', 'prohlubování kvalifikace je povinen hradit zaměstnavatel'],
        'DEAGO': ['886 courses with $232,100', 'not stated in 23 FAs', '92 instances of delayed', '6 to 554 days', '$4.22 million in ETSS'],
        'QSG21': ['4,217,500', '156 of the 212', 'incorrect attendance records for 38', '$13,300'],
        'QSM2312': ['8,000 learners', '44% found new roles', 'not tracked the wage outcomes', 'shorter courses'],
        'QST24F': ['no longer requires a minimum 75% attendance', 'completed surveys verified against', 'up to the most recent 24 months'],
        'QSTFN': ['1 July 2027', '12-month historical', '75% course attendance score', '40% of enrolment'],
        'QSTPQ': ['10 working days', '$3,052', 'Effective 1 Jan 2027'],
        'QSTSW': ['within six (6) months', 'fourteen (14) calendar days from the assessment date'],
        'QST2R': ['Engage the industry', 'Inform learners of assessment results, and appeal process.'],
        'QSF6550': ['1,795 WSPostDip and 749 WSCert participants', 'one-to-one nearest neighbour'],
        'QNINT': ['29% tegenover 24%', '12 maanden nadat de opleiding is gestart'],
        'QNFIN': ['Totaal -0,3% -0,3% 72.990', 'Totaal -0,2% 0,4% 35.626', 'in de eerste twee tijdvakken', '5,2 procentpunten meer'],
        'QNLOR': ['Staatscourant 2021, 35685', 'aanwezigheids- of deelnemingspercentage van ten minste 80%'],
        'QNL23': ['ingang van 4 september 2023', 'ten onrechte een bewijs van deelname heeft verstrekt'],
        'QNMQA': ['Bij vroegtijdig stoppen hoeft de subsidie niet terugbetaald te worden.', 'Er wordt niet geloot.'],
        'QNMP': ['Binnen 35 weken', 'ondertekend zijn door de deelnemer en de opleider'],
    }
    for k, strings in passages.items():
        page = text(k)
        for excerpt in strings:
            assert excerpt in page, (k, excerpt)
    with ZipFile(cache / 'QNMFM') as z:
        form = ' '.join(ElementTree.fromstring(z.read('content.xml')).itertext())
    assert all(s in form for s in ('gestart met', 'kosteloos', 'Handtekening deelnemer', 'Handtekening opleider/docent'))


def desk():
    rows = load('desk.csv')
    assert set(rows) == {s + n for s in 'ABCR' for n in '12'}
    obstacles = {}
    for k, row in rows.items():
        v = {field: int(value) for field, value in row.items() if field not in ('id', 'item', 'route')}
        n, rest = divmod(v['signed_units'], v['pack'])
        packs = n + bool(rest)
        cost = packs * v['price_czk'] + v['freight_czk']
        assert (packs, cost) == (v['checked_packs'], v['checked_total_czk'])
        obstacles[k] = (bool(rest), cost > v['limit_czk'], v['offered_day'] > v['due_day'])
        same = (v['draft_packs'], v['draft_total_czk'], v['draft_day']) == (packs, cost, v['offered_day'])
        route = 'refer' if any(obstacles[k]) else 'pass' if same else 'correct'
        assert row['route'] == route
    assert {k: v for k, v in obstacles.items() if any(v)} == {
        'B2': (False, True, True), 'C2': (True, False, False), 'R2': (False, True, False)}
    assert all(sum(rows[k]['route'] == 'pass' for k in rows if k.startswith(s)) == 1 for s in 'ABC')
    assert 8 * 240 + 90 == 2010 and 8 * 15 == 120
    assert 6 * 95 + 80 == 650 and 5 * 10 > 48 > 4 * 10
    assert 2 ** 2 == 4  # One of two teams in each of two settings
    minutes = [16 * (15 + 3*20 + 30 + 15), 4 * (15 + 15 + 3*20 + 30),
               4 * (15 + 30 + 15 + 4*15), 2 * 16 * 3 * 10, 12 * 60, 8 * 60]
    assert minutes == [60 * h for h in (32, 8, 8, 16, 12, 8)]
    hours = sum(minutes) // 60
    repair = 2*4 + 2*2 + 2*2
    assert [hours * rate for rate in (375, 750, 1125)] == [31500, 63000, 94500]
    assert (hours + repair) * 750 == 75000 and repair * 750 == 12000
    assert 42 * 8 == 3 * 16 * 7 and 41 * 8 < 3 * 16 * 7


def run():
    desk()
    count = examine()
    terms = load('terms.csv')
    assert set(terms) == {'QCD2', 'QCD3', 'QCD4', 'QCD5'}
    assert all(r['ordinary_hours'] == '40' and r['ordinary_percent'] == '80' for r in terms.values())
    assert {k for k, r in terms.items() if r['excluded_points'] != '5+7'} == {'QCD5'}
    assert terms['QCD5']['excluded_points'] == '6+8'
    assert [terms[k]['charge_cross_refs'] for k in sorted(terms)] == ['7+9', '2+11', '8', '2+12']
    if '--raw' in sys.argv:
        paired_text(terms)
        peer_checks()
    assert full_price_share(20000, 35000) == (15346, 4654)
    assert full_price_share(20000, 10000) == (10000, 10000)
    assert full_price_share(20000, 35000, False) == (20000, 0)
    assert not ordinary(45, 39) and not ordinary(60, 40)
    assert ordinary(45, 40) and ordinary(50, 40) and ordinary(60, 48)
    assert exceptional(20000, 50, 30, 10) == 16000
    assert exceptional(20000, 50, 30, 9) is None
    for total in range(40, 101):
        threshold = max(40, (4 * total + 4) // 5)
        for actual in range(total + 1):
            assert ordinary(total, actual) == (actual >= threshold)
            for accepted in range(total - actual + 1):
                value = exceptional(20000, total, actual, accepted)
                if value is not None:
                    assert 16000 <= value <= 20000 and value * total == 20000 * (actual + accepted)
                else:
                    assert Fraction(actual + accepted, total) < Fraction(4, 5)
    assert [i for i in range(50) if 120 <= (15 - 6)*i <= 180] == list(range(14, 21))
    print(count, 'sources, four documents, conflicting references and conditional examples, eight decisions and trial budget checked.')


if __name__ == '__main__':
    run()
