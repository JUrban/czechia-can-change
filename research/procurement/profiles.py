"""Rebuild category counts from the Moravian-Silesian Region's public purchase profiles."""
from collections import Counter, defaultdict
from datetime import datetime
import csv
from decimal import Decimal
from pathlib import Path
import re
import argparse
import json

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / '.cache'
IDS = [*range(266, 283), *range(286, 300)]
STATUS = ['Zařazen', 'Vyřazen', 'Vyřazen pro nízkou nabídkovou cenu',
          'Odstoupil', 'Odmítl uzavřít smlouvu', 'Neposkytl zadavateli součinnost']


def title(element):
    return ' '.join(element.text_content().split())


def listed(table, width):
    for tr in table.xpath('.//tbody/tr'):
        cells = [title(cell) for cell in tr.xpath('./td')]
        if cells == ['Žádná data']:
            continue
        assert len(cells) == width, cells
        yield cells


def parse_day(s):
    return datetime.strptime(s[:10], '%d.%m.%Y').date().isoformat() if s != '-' else ''


def retrieve(i):
    from lxml import html
    code = 'BID' + str(i)
    p = html.fromstring((CACHE/code).read_text(encoding='utf-8'))
    url = json.loads((CACHE/(code+'.meta')).read_text())['url']
    key = url.rsplit('/', 1)[1]
    src = (CACHE/(code+'.txt')).read_text(encoding='utf-8').splitlines()

    def field(name):
        return src[src.index(name)+1]

    purchase = field('Název veřejné zakázky')
    assert purchase.startswith('Nákup léčivých přípravků') and field('IČO') == '70890692'
    posted = parse_day(field('Datum zveřejnění na profilu zadavatele'))
    ref = field('Identifikátor veřejné zakázky')
    headings = p.xpath('//h2[contains(., "kategorie - ")]')
    assert len(headings) * 2 == len(p.xpath('//table'))
    rows = []
    companies = set()
    for h in headings:
        number, item = title(h).split('. kategorie - ', 1)
        header = h.getparent().getparent().getnext()
        detail, offers, selected = header, header.getnext(), header.getnext().getnext()
        m = re.fullmatch(r'Název kategorie (.*?) Stav kategorie (.*?) Stav kategorie (.+?) Datum uzavření smlouvy VZ (.*?) Datum zrušení VZ (.*)', title(detail))
        assert m, (code, number, title(detail))
        label, ident, result, signed, cancelled = m.groups()
        assert label == item and number == ident, (item, label, ident, number)
        assert result in ('Zadaná', 'Zrušená')
        signed, cancelled = parse_day(signed), parse_day(cancelled)
        assert result == 'Zadaná' and signed and not cancelled or result == 'Zrušená' and cancelled and not signed, (code, number, result,signed,cancelled)
        assert title(offers).startswith('Seznam účastníků')
        assert title(selected).startswith('Specifikace vybraného dodavatele')
        offer = {}
        for _, ico, status, _, _, quoted in listed(offers, 6):
            assert status in STATUS and ico not in offer and re.fullmatch('[0-9]{8}', ico)
            assert quoted.endswith(' bez DPH - s DPH')
            net = quoted.split(' bez DPH')[0].replace(' ', '').replace(',', '.')
            offer[ico] = (status, None if net=='-' else Decimal(net))
        companies.update(offer)
        selection = list(listed(selected, 5))
        assert len(selection) <= 1 and all(not any(row[2:]) for row in selection)
        selected_id = selection[0][1] if selection else ''
        assert not selected_id or selected_id in offer, (code, number)
        total = len(offer)
        active = [value for status, value in offer.values() if status == STATUS[0]]
        quoted = [value for status, value in offer.values() if value is not None]
        tied = '' if not active or None in active else int(active.count(min(active)) > 1)
        types = Counter(status for status, _ in offer.values())
        rows.append(dict(source=code, profile=key, reference=ref, purchase=purchase.split('přípravků')[-1].strip(),
                         posted=posted, category=number, item=item, status=result, signed=signed, cancelled=cancelled,
                         firms=total,listed=types[STATUS[0]], excluded=types[STATUS[1]], low=types[STATUS[2]],
                         withdrew=types[STATUS[3]], refused=types[STATUS[4]], no_assistance=types[STATUS[5]],
                         priced=len(quoted), lowest_tied=tied, selected_status=offer[selected_id][0] if selected_id else ''))
    # Re-count the ties from the separate text conversion of the profiles. Every tie in this
    # version has the same displayed net amount for ALL listed suppliers, not just two.
    chunks = '\n'.join(src).split('Seznam účastníků\n')[1:]
    assert len(chunks) == len(rows)
    for row, chunk in zip(rows, chunks):
        row['firms_in_call'] = len(companies)
        bids = chunk.split('Specifikace vybraného dodavatele')[0]
        assert len(re.findall(r'\n\d{8}\n', bids)) == row['firms']
        prices = re.findall(r'\n\d{8}\nZařazen\n[^\n]+\n[^\n]+\n(.*) bez DPH', bids)
        assert len(prices) == row['listed']
        tied = '' if not prices or '-' in prices else int(len(prices)>1 and len(set(prices))==1)
        assert row['lowest_tied'] == tied
    return rows


def validate(rows):
    assert len(rows) == len({(r['profile'], r['category']) for r in rows}) == 541
    group = defaultdict(list)
    for r in rows:
        group[r['profile']].append(r)
        assert int(r['firms']) == sum(int(r[k]) for k in ('listed','excluded','low','withdrew','refused','no_assistance'))
        assert r['posted'] >= (r['signed'] or r['cancelled']) and bool(r['signed']) != bool(r['cancelled'])
        assert bool(r['signed']) == (r['status'] == 'Zadaná')
    assert len(group) == 31 and len({r['reference'] for r in rows}) == 30
    assert {r['profile'] for r in rows if r['reference']=='P22V00000001'} == {'2718','3135'}
    assert sum(int(r['firms']) for r in rows) == 1164
    awards = [r for r in rows if r['signed']]
    cancelled = [r for r in rows if r['cancelled']]
    assert len(awards)==436 and len(cancelled)==105
    assert (sum(r['firms']=='1' for r in awards),sum(r['listed']=='1' for r in awards)) == (102,103)
    assert Counter(min(2, int(r['firms'])) for r in cancelled) == {0:54,1:27,2:24}
    assert Counter(r['selected_status'] for r in cancelled) == {'':103,'Odmítl uzavřít smlouvu':2}
    assert sum(bool(r['selected_status']) for r in rows)==438
    assert {r['selected_status'] for r in awards} == {'Zařazen'}
    assert Counter(r['lowest_tied'] for r in awards if int(r['listed'])>1)=={'1':323,'0':3,'':7}
    assert sorted((r['profile'],r['category']) for r in awards
                  if int(r['listed'])>1 and r['lowest_tied']=='0') == [('6004','1'),('6004','2'),('6376','1')]
    assert sum(int(r['firms']) - int(r['priced']) for r in rows) == 22
    assert {r['source'] for r in rows if r['firms']!=r['priced']} == {'BID274','BID280'}
    assert len(group['5467']) == 4 and all(r['firms']=='1' and r['firms_in_call']=='3' for r in group['5467'])
    drug = [r for r in rows if r['item']=='DOBUTAMINE, inj, 250 mg']
    assert len(drug)==5 and sum(bool(r['signed']) for r in drug)==4
    latest = next(r for r in drug if r['profile']=='6251')
    assert (latest['category'],latest['withdrew'],latest['refused'],latest['cancelled']) == ('10','2','1','2026-09-03')
    print('31 profile URLs, 541 categories, 1,164 participant rows. 436 awards and 105 cancellations.')
    print('Awarded with multiple Zařazen rows: 323 displayed ties, 3 differences, 7 missing.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', action='store_true', help='Also repeat extraction from public documents saved in .cache')
    args = parser.parse_args()
    with (HERE/'categories.csv').open(encoding='utf-8', newline='') as f:
        saved = list(csv.DictReader(f))
    validate(saved)
    if args.raw:
        links = set()
        for i in (246,283):
            text=(CACHE/f'BID{i}.links').read_text(encoding='utf-8')
            links.update(re.findall(r'^Nákup léčivých přípravků .+? https://profily.proebiz.com/verejne-zakazky/(\d+)$',text,re.M))
        assert links == {r['profile'] for r in saved}
        categories = [{k:str(v) for k,v in row.items()} for i in IDS for row in retrieve(i)]
        assert categories == saved
        assert (CACHE/'BID312.txt').read_text().count('splnil podmínky účasti') == 9
        assert (CACHE/'BID267.txt').read_text().split('10. kategorie - DOBUTAMINE')[1].split('11. kategorie')[0].count('87 047,10 bez DPH') == 3
        assert '5. 11. 2028' in (CACHE/'BID311.txt').read_text()
        print('Two lists, all profile categories and tie checks matched.')


if __name__ == '__main__':
    main()
