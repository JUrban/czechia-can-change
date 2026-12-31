"""Reproduce the dates and rows. Add --raw for the two complete TenderNed sheets and document checks."""
import argparse
import csv
from datetime import date
import hashlib
from pathlib import Path
import re
import unicodedata
import zipfile

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / '.cache'
LINKS = {'214845': 'BID192', '280352': 'BID194', '262891': 'BID196',
         '282120': 'BID198', '280784': 'BID200', '302069': 'BID202'}
PAIRS = {'293845': '214845, 280352', '363441': '262891, 282120', '388586': '280784, 302069'}
COLS = 'A B C V BI BJ BV BX BZ'.split()


def read_csv(name):
    with (HERE/name).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def elapsed(start, end):
    return (date.fromisoformat(end) - date.fromisoformat(start)).days


def batches(sheet):
    """These files have compact default-namespace XML with a row closing tag per row."""
    pending = b''
    while chunk := sheet.read(1 << 20):
        rows = (pending + chunk).split(b'</row>')
        pending = rows.pop()
        yield from rows
    assert b'<row ' not in pending and b'</sheetData>' in pending


def extract(key):
    # Confirm the reference numbers across both sheets, independently of any title or award.
    from lxml import etree
    with zipfile.ZipFile(CACHE/key) as z:
        sheets = etree.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet')
        assert sheets[1].get('name') == 'OpenData sheet'
        strings = []
        with z.open('xl/sharedStrings.xml') as f:
            for _, item in etree.iterparse(f, events=('end',), tag='{*}si'):
                strings.append(''.join(item.itertext()))
                item.clear()
                while item.getprevious() is not None:
                    del item.getparent()[0]

        def decode(row):
            cells = {}
            for col, attr, value in re.findall(rb'<c r="([A-Z]+)[0-9]+"([^>]*?)><v>([^<>]+)</v>', row):
                cells[col.decode()] = strings[int(value)] if b't="s"' in attr else value.decode()
            return cells

        with z.open('xl/worksheets/sheet2.xml') as sheet:
            rows = batches(sheet)
            heading = decode(next(rows))
            assert [heading[k] for k in COLS] == [
                'ID publicatie', 'Tenderned kenmerk', 'Publicatiedatum', 'Publicatie type',
                'Perceel volgnummer', 'Perceel titel', 'Datum gunning', 'Aantal inschrijvingen',
                'Naam gegunde onderneming']
            for i, row in enumerate(rows, 2):
                ref = re.search(rb'<c r="B[0-9]+"([^>]*?)><v>([^<>]+)</v>', row)
                assert ref, (key, i)
                value = strings[int(ref[2])] if b't="s"' in ref[1] else ref[2].decode()
                if value not in PAIRS:
                    continue
                cells = decode(row)
                assert f'<row r="{i}"'.encode() in row
                assert cells['BH'] == PAIRS[value] and cells['B'] == value
                if cells['A'] == '280352':
                    assert cells['U'] == 'Aankondiging van een gegunde opdracht'
                    assert cells['V'] == 'Vroegtijdige beëindiging'
                yield [key, str(i)] + [cells.get(k, '') for k in COLS] + [LINKS[cells['A']]]
            print(key, i - 1, 'data rows inspected')


def cost_checks():
    # Teaching assumptions from porada.md. Cash staff cost is unchanged in this scenario.
    exercise = (HERE/'porada.md').read_text(encoding='utf-8')
    number = lambda n: f'{n:,}'.replace(',', ' ')
    time, premium, saving = 80 * 600, 2_000, 300_000
    for d in (0, 30, 60, 90, 150):
        extra = d * premium
        all_in = extra + time
        share = 100 * all_in / saving
        assert f'|{d} dní|{number(extra)} Kč|{number(all_in)} Kč|{share:.0f} %' in exercise
    for risk, cash, net in ((0, 30_000, -18_000), (.2, -10_000, -58_000)):
        assert .5 * saving - risk * 200_000 - 60 * premium == cash
        assert cash - time == net
        assert all(number(abs(n)) + ' Kč' in exercise for n in (cash, net))


def study_checks(text=None):
    """Check transcriptions and normal intervals. No re-estimation."""
    paper = (HERE/'price.md').read_text(encoding='utf-8')
    # Table title, interaction row substring, column in that row, coefficient, SE, decimal places
    rows = [
        ('Table 3: Effect', 'Treated × After -0.0895', 3, -.0799, .0183, 2),
        ('Table 3: Effect', 'Treated × After (>75%)', 0, -.0700, .0325, 2),
        ('Table A13: Main', 'Treated × After -0.0634', 1, -.0620, .0262, 2),
        ('Table A13: Main', 'Treated × After -0.0634', 2, -.0497, .0335, 2),
        ('Table A17: Reform', 'Treated × After -0.000599', 2, .00416, .0045, 3),
        ('Table 4: Construction', 'Treated × After 0.0230', 2, .0231, .1425, 2),
        ('Table OA6: Relative', 'Treated × After (2014–2015)', 3, .00494, .0170, 2),
        ('Table OA6: Relative', 'Treated × After (2015–)', 3, .0109, .0173, 2)]
    lines = [' '.join(s.split()) for s in text.splitlines()] if text else []
    for table, row, col, b, se, places in rows:
        if lines:
            first = next(i for i, s in enumerate(lines) if s.startswith(table))
            i = next(i for i in range(first, first+40) if lines[i].startswith(row))
            vals = lambda s: [float(x) for x in re.findall(r'-?\d+\.\d+', s)]
            assert vals(lines[i])[col] == b and vals(lines[i+1])[col] == se, (table, row)
        for val in (b, b - 1.96 * se, b + 1.96 * se):
            n = f'{100 * val:+.{places}f}'.replace('-', '−')
            assert n in paper, n
    assert f'{.0702/.0971:.1%}' in paper and f'{.211 * .07:.3%}' in paper


def raw_checks(sources, records):
    for k, item in sources.items():
        with (CACHE/k).open('rb') as f:
            h = hashlib.sha256()
            for chunk in iter(lambda: f.read(1 << 20), b''):
                h.update(chunk)
        assert h.hexdigest() == item['sha256'], (k, 'source changed, inspect before using')

    def body(key):
        text = (CACHE/(key+'.txt')).read_text(encoding='utf-8')
        return ' '.join(unicodedata.normalize('NFKC', text).split())

    anchors = {
        'LTD1': ['-0.0971∗∗∗ -0.0702∗∗∗', 'Within-supplier (disciplining) 72% 86%',
                 'Main pre-period Treated 465 15.7 5 80.9% 50.8%', '0.700 2.839 28.85',
                 'Delivery delays are unavailable', 'Long-window single-bid share > 75% 2.48'],
        'BID46': ['až do doby rozhodnutí o výběru nejvhodnější nabídky, pokud byla'],
        'BID91': ['do dne 1. 10. 2020', 'ze dne 26. 10. 2021', '22. 2. 2022',
                  'nevznikaly časové mezery'],
        'BID159': ['tento důvod zrušení může zadavatel'],
        'BID137': ['V § 127 odst. 2 písm. h) se část věty za středníkem'],
        'BID143': ['151. V § 127 odst. 2 písm. h) se část věty za středníkem'],
        'BID160': ['151. V § 127 odst. 2 písm. h) se část věty za'],
        'HCZKS': ['h) je v zadávacím řízení jediný účastník zadávacího řízení.',
                  '3 měsíců od skončení zadávací lhůty', 'Vyloučenému účastníku'],
        'BID165': ['7 juni 2021', '3 september 2021', 'wijst het gevorderde af', '15 november 2021'],
        'BID180': ['Den Haag, 4 juni 2021'],
        'BID192': ['aan één inschrijver mag worden gegund: 1', '360.000 Tolkuren'],
        'BID196': ['aan één inschrijver mag worden gegund: 3', '8.000 Tolkuren'],
        'BID200': ['Datum: 12/12/2022'],
        'BID202': ['06/02/2023', 'Aantal inschrijvingen van mkb-bedrijven: 2',
                   'Laagste offerte: 1,00 / Hoogste offerte: 1,00'],
        'QSG21': ['Two of the five contracts were also mentioned at paragraph 88.',
                  'same or higher overall evaluation score', '$15,769 and $17,209'],
        'DEAGO': ['7 key compliance areas', 'clearance are obtained for single bids',
                  'their bids might not have been genuine']
    }
    study_checks((CACHE/'LTD1.txt').read_text(encoding='utf-8'))
    for k, checks in anchors.items():
        text = body(k)
        for anchor in checks:
            assert anchor in text, (k, anchor)
    for k in ('BID196', 'BID200'):
        assert all(t in body(k) for t in ('500 opdrachten', '2.500 Tolkuren', '15.000 Tolkuren'))
    assert body('BID192').count('60.000 Tolkuren op jaarbasis') == 2
    assert body('BID196').count('80.000 Tolkuren op jaarbasis') == 2
    parts = re.split(r'Opdracht nr\.: (\d+)', body('BID198'))
    assert parts[1::2] == ['1', '2', '3', '4']
    for number, content in zip(parts[1::2], parts[2::2]):
        counts = re.findall(r'Aantal inschrijvingen: (\d+)', content)
        assert counts == [r['offers'] for r in records if r['id'] == '282120' and r['item'] == number]
        if number == '3':
            assert 'geen inschrijvingen of deelnemingsaanvragen ontvangen, of deze zijn allemaal afgewezen' in content
    assert re.findall(r'Aantal inschrijvingen: (\d+)', body('BID202')) == ['2']
    actual = [r for key in ('BID179', 'BID190') for r in extract(key)]
    assert actual == [list(r.values()) for r in records]
    print('All saved sources, selected text anchors and twelve rows matched.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', action='store_true')
    raw = parser.parse_args().raw
    readings = read_csv('readings.csv')
    sources = {r['id']: r for r in readings}
    assert len(sources) == len(readings) == len({r['sha256'] for r in readings}) == 112
    for r in readings:
        assert r['locator'] and r['url'].startswith('https://')
        assert re.fullmatch('[a-f0-9]{64}', r['sha256'])
        date.fromisoformat(r['accessed'])
    cited = set()
    for path in HERE.glob('*.md'):
        cited.update(re.findall(r'\[(BID\d+|QSG21|DEAGO|HCZKS|LTD1|DESGPP1)\b', path.read_text()))
    cited.update(r['source'] for r in read_csv('categories.csv'))
    assert set(sources) == cited, (set(sources)-cited, cited-set(sources))
    records = read_csv('notices.csv')
    assert len(records) == len({(r['workbook'], r['row']) for r in records}) == 12
    assert {r['id']: r['notice'] for r in records} == LINKS
    for ref, pair in PAIRS.items():
        assert sorted({r['id'] for r in records if r['procedure'] == ref}) == pair.split(', ')
    award = [r for r in records if r['offers']]
    assert [(r['id'], r['item'], r['offers']) for r in award] == [
        ('282120', '4', '2'), ('282120', '2', '4'), ('282120', '1', '4'), ('302069', '', '2')]
    assert len({r['supplier'] for r in award}) == 2
    assert all(r['supplier'] and r['contract_date'] for r in award)
    assert all(not r['supplier'] and not r['contract_date'] for r in records if not r['offers'])
    published = {r['id']: r['date'] for r in records}
    assert elapsed('2020-10-01', '2021-10-26') == 390
    assert elapsed('2021-09-03', published['280352']) == 445
    assert elapsed(published['280784'], '2022-12-12') == 15
    assert elapsed(award[-1]['contract_date'], published['302069']) == 143
    assert published['262891'] < published['280352'] < published['280784'] < published['282120']
    print('112 records cited. Six publications, three references, four award rows, two supplier names.')
    cost_checks()
    study_checks()
    print('Five delay scenarios, two price risks and eight uncertainty intervals checked.')
    if raw:
        raw_checks(sources, records)


if __name__ == '__main__':
    main()
