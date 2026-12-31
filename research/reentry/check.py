"""Conditional feasibility checks for Brno, not individual or daily service data."""
from calendar import isleap
import csv
from datetime import date, timedelta
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / '.cache'


def matching_nights(n, capacity, mean, pct):
    # Both displayed numbers rounded to a tenth. Half up, positive quantities.
    m, p = int(D(mean) * 10), int(D(pct) * 10)
    return [t for t in range(n * capacity + 1)
            if (2*m-1)*n <= 20*t < (2*m+1)*n
            and (2*p-1)*capacity*n <= 2000*t < (2*p+1)*capacity*n]


def bound(row):
    y = int(row['year'])
    n = 365 + isleap(y)
    m = matching_nights(n, 50, row['masna_mean'], row['masna_use_pct'])
    d = matching_nights(n, 90, row['podnasepni_combined_mean'], row['podnasepni_combined_pct'])
    # Conditional on 40 CZK for every night at both sites and exact annual matching.
    total, rem = divmod(int(row['night_revenue_both_czk']), 40)
    assert not rem and m and d
    # Residual for 40 non-night-shelter places within the second building.
    other = min(m) + min(d) - total, max(m) + max(d) - total
    print(y, 'Masná', (min(m), max(m)), 'DSP (combined)', (min(d), max(d)),
          'both night shelters at 40', total, 'residual', other, 'ceiling', 40*n)
    assert (other[0] > 40*n) == (y == 2024)
    if y == 2024:
        # Alternative only. Full months Jun–Aug unavailable for 25 of the 50 places.
        possible = [(t, b + t - total) for t in range(50*n-25*92+1) for b in d
                    if 8155*(50*n-25*92) <= 10000*t < 8165*(50*n-25*92)]
        assert all(0 <= z <= 40*n for t, z in possible) and possible
        print('Adjusted scenario 2024', min(possible), max(possible))
    if y == 2025:
        fridays = sum((date(y, 1, 1)+timedelta(days=i)).weekday()==4 for i in range(n))
        assert fridays == 52 and other[1] <= 40*n
        # Construct complete schedules, not just two inequalities.
        for nights in m:
            assert 0 <= total - nights <= 50*n
            for friday_use in range(51):
                q, r = divmod(nights - friday_use * fridays, n-fridays)
                schedule = [friday_use]*fridays + [q]*(n-fridays-r) + [q+1]*r
                assert len(schedule)==n and sum(schedule)==nights
                assert min(schedule)>=0 and max(schedule)<=50
        grants = sum(D(row['night_grant_'+s+'_thousand'])*1000 for s in ('masna','podnasepni'))
        assert grants == 6681800
        print('All', 51*len(m), 'Friday schedules fit. Grants', grants, 'CZK')


def raw_doc(key):
    path = CACHE / key
    with (HERE/'sources.csv').open() as f:
        source = next(r for r in csv.DictReader(f) if r['id']==key)
    assert sha256(path.read_bytes()).hexdigest()==source['sha256']
    # The Dutch report's icon fonts generate repeated Poppler notices.
    # Require successful extraction and verify text anchors at the cited pages.
    result = subprocess.run(['pdftotext','-layout',path,'-'], capture_output=True, check=True)
    return result.stdout.decode().split('\f')


def raw_brno(row):
    doc = raw_doc(row['report'])
    def page(field):
        return doc[int(row[field])-1]
    def compact(s):
        return re.sub(r'\s+', '', s).replace(',', '.')
    def item(field, pattern):
        return compact(next(line for line in page(field).splitlines() if re.search(pattern, line)))
    p = page('capacity_page')
    assert 'MSKSP' in p and 'noclehárna' in p and 'krizová pomoc' in p
    assert compact('Kapacita celkem 90 36 92') in compact(p)
    assert ('50/25' in p) == (row['year']=='2024')
    for prefix, first, last in [
            ('Průměrný počet', 'podnasepni_combined_mean','masna_mean'),
            ('Využití kapacity', 'podnasepni_combined_pct','masna_use_pct')]:
        line = item('capacity_page', prefix)
        assert row[first] in line and line.endswith(row[last]+'*')
    assert row['night_revenue_both_czk'] in item('revenue_page', r'^\s*Ubytování\s+0')
    for s, name in [('masna','Masná'),('podnasepni','Podnásepní')]:
        grant = item('grant_page',r'^\s*'+name+r'\s+0')
        assert row['night_grant_'+s+'_thousand'] in grant
        if s=='masna':
            assert row['crisis_grant_masna_thousand'] in grant


def recover(n, percentages):
    # Table cells are percentages to one decimal place, encoded as tenths of one percent.
    cells=[]
    for p in percentages:
        fits=[x for x in range(n+1) if n*(2*p-1) <= 2000*x < n*(2*p+1)]
        assert len(fits)==1
        cells.append(fits[0])
    assert sum(cells)==n
    return cells


def parole(raw):
    universe=[93,27,3,14]  # for, against, missing, ambiguous, p. 103
    assert sum(universe)==137==83+42+7+5
    with_home=recover(121,[760,99,25,116])
    without=recover(5,[200,800,0,0])
    residual=[a-b-c for a,b,c in zip(universe,with_home,without)]
    assert residual==[0,11,0,0]
    table6=[recover(n,[pct,1000-pct]) for n,pct in
            [(9,0),(2,500),(19,737),(48,833),(42,905)]]
    assert [sum(t) for t in zip(*table6)]==universe[:2]
    print('PMS housing rows',with_home,without,'residual',residual,'factor rows',table6)
    if raw:
        doc=raw_doc('REL92')
        p=' '.join(doc[106].replace('\u00ad','').split())
        for s in ['76,0 9,9 2,5 11,6 121','20,0 80,0 0 0 5','0 0 100 9',
                  '1 50,0 50,0 2','2 73,7 26,3 19','3 83,3 16,7 48','4 90,5 9,5 42']:
            assert s in p
        assert all(s in doc[104] for s in ['93 případech','ve 27 případech','14 případech','ve 3 případech'])
        assert 'U 29 (tj. 17 %)' in doc[101]
        assert 'v pátek' in doc[140]


def peers(raw):
    # If and only if both Dutch publications concern the same 119 signers.
    assert 119 == 23 + 96 and 96 == 16 + 15 + 65 == 17 + 79
    assert 79 == 44 + 12 + 23 and 103 == 96 + 7
    overlaps = [x for x in range(97) if 0 <= 103-x <= 23]
    assert (min(overlaps), max(overlaps)) == (80, 96)
    assert round(23/96*100) == 24 and round(23/119*100) == 19
    print('Dutch comparison, starters among matched', min(overlaps), max(overlaps))
    if not raw:
        return
    with (HERE/'sources.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len({r['id'] for r in rows}) == len(rows)
    for row in rows:
        key = row['id']
        assert sha256((CACHE/key).read_bytes()).hexdigest() == row['sha256'], key
    pages = {
        'REL128': {3:['360,5','152,7','3,5','1,5','gedeeld door 4,3'],
                   4:['60%','19%','niet significant']},
        'REL129': {10:['119 van de 223'],17:['103 deelnemers'],19:['96 unieke','96 + 7 = 103']},
        'REL130': {38:['Wonen 76% 66%'],39:['65 deelnemers'],40:['23 nooit gestart 17 uitgevallen'],
                   42:['12 van die 23'],43:['11 PI’s en 51 gemeenten'],44:['slechts drie, ook']},
        'REL74': {7:['18.2% 19.9%', '21.3% 21.9%', 'day reporting order'],
                  9:['4,545 4,448 4,887']}}
    for key, checks in pages.items():
        doc=raw_doc(key)
        for page, anchors in checks.items():
            body=' '.join(doc[page-1].split())
            for phrase in anchors:
                assert phrase in body, (key, page, phrase)
    from lxml import html
    answer = ' '.join(html.fromstring((CACHE/'REL106').read_bytes().decode()).itertext())
    for phrase in ['versus non-participants', '29.1%', '28.9%', '18.2%', '19.9%', '159 inmates', '31st December']:
        assert phrase in answer, phrase


def pisek(raw):
    from datetime import date
    assert (date(2027,2,15) - date(2027,1,15)).days == 31
    assert [40 - 18 - active for active in range(17)] == list(range(22,5,-1))
    if raw:
        for key, stamp in (('REL248','2023-06-23'),('REL256','2024-04-08')):
            assert 'article:published_time" content="'+stamp in (CACHE/key).read_text()
        from lxml import html
        record=' '.join(html.fromstring((CACHE/'REL256').read_bytes().decode()).text_content().split())
        for s in ('celkem 40 osob', '18 osob program', '16 míst','57 885 000'):
            assert s in record, s
        general=' '.join(raw_doc('REL252')[0].split())
        assert '4 měsíce před termínem podání návrhu' in general
        house=subprocess.check_output(['pdftotext','-raw',CACHE/'REL251','-']).decode()
        assert 'čtyři měsíce před' in house and '22:00 do 6:00' in house
    print('Checked Písek lead times, reports and 17 capacity scenarios.')


def journeys(raw):
    assert sum([10,15,25,35,15]) == 100
    assert 20_000//2 - 8800 == 1200
    assert 3*450 - (20_000//2 - 8800) == 150
    assert (6 + 2 + 2)*600 == 6000
    assert [len(set(records)) for records in (
        [(0,0)]*4, [(0,day) for day in range(4)], [(person,0) for person in range(4)]
    )] == [1,4,4]
    if not raw:
        return
    from zipfile import ZipFile
    from xml.etree import ElementTree as ET
    def text(key):
        with ZipFile(CACHE/key) as z:
            xml=ET.fromstring(z.read('word/document.xml'))
        return ' '.join(' '.join(''.join(p.itertext()) for p in xml.findall('.//{*}p')).split())
    rules=text('REL237')
    for s in ['do vězeňských zařízení','platby za převoz klienta','20 000 Kč na každý jeden celý úvazek',
              'Za každý den a klienta je počítána jedna jednotka','Je-li celková rozdělovaná částka nižší',
              '19 % z vyšší','Počet případů za uzavřený předchozí rok (SZSP)']:
        assert s in rules,s
    assert 'do 2. dubna 2026' in text('REL236')
    old=raw_doc('REL238')
    assert 'vězeňských zařízení' in old[5] and 'platby za převoz klienta' in old[10]
    form=raw_doc('REL216')
    assert 'vyplňte nový formulář' in form[0]
    assert 'Datum propuštění' in form[1] and 'Ostatní společně posuzované osoby' in form[1]
    assert 'v hotovosti' in form[3]
    book=raw_doc('REL181')
    assert 'driekwart van de kortverblij' in book[116] and 'Samen Starten' in book[196]
    assert 'Binnen de eerste 15 dagen' in raw_doc('REL188')[0]
    print('Grant exclusions, travel, the emergency form and Zwolle timing verified.')


if __name__ == '__main__':
    if '--list' in sys.argv:
        with (HERE/'sources.csv').open() as f:
            for source in csv.DictReader(f):
                print(source['id'], source['url'])
        sys.exit()
    with (HERE/'brno.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert [r['year'] for r in rows] == ['2023','2024','2025']
    for row in rows:
        bound(row)
        if '--raw' in sys.argv:
            raw_brno(row)
    if '--raw' in sys.argv:
        fee = raw_doc('REL176')[0]
        assert '40,-- Kč' in fee and '25. dni' in fee and 'Podnásepní' in fee and 'Masná' in fee
        assert (CACHE/'REL176').read_bytes()==(CACHE/'REL177').read_bytes()
    parole('--raw' in sys.argv)
    peers('--raw' in sys.argv)
    journeys('--raw' in sys.argv)
    pisek('--raw' in sys.argv)
