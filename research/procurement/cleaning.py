"""Independent arithmetic and published formula checks for the two cleaning files."""
from argparse import ArgumentParser
import csv
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / '.cache'


def check_scores():
    annual = 3775234 + 29347 + 149830
    assert annual == 3954411 and annual * 4 == 15817644
    assert D(annual) * D('1.21') == D('4784837.31')

    def points(price, wage, references, improvements):
        p = (30 * D(annual) / price).quantize(D('.01'), rounding=ROUND_HALF_UP)
        # Exact half-crown amounts in these examples. No interpolation between steps.
        assert 100 <= wage and 2*wage == int(2*wage)
        w = min(100, 2 * (wage-100)) * D('.4')
        return p + w + D(references) * D('.2') + improvements

    assert points(annual, 150, 80, 10) == 96
    assert points(annual, 180, 80, 10) == 96
    assert points(4_500_000, 150, 100, 10) == D('96.36')
    assert points(4_500_000, 150, 80, 10) == D('92.36')
    assert points(4_561_904, 150, 100, 10) == D('96.01')
    assert points(4_561_905, 150, 100, 10) == D('96.00')
    # Regional scoring basket includes one general clean and illustrative units of extras.
    regular = D('20493952.52') + D('1639516.24') + D('819758.00')
    extra = 2 * (150 * 250 + 40 * 500) + 15 * 3000 + 20 * 320
    assert regular == D('22953226.76') and regular + D('448594.50') + extra == D('23568221.26')
    assert D('24000000') - regular == D('1046773.24')
    assert D('30204188.34') + D('531400.56') + extra * D('1.10') == D('30918628.90')
    assert D('569395.57') * 3 == D('1708186.71')


def paid_rows():
    text = (CACHE/'BID226.txt').read_text(encoding='utf-8')
    data = text.split('Skutečně uhrazená cena\n')[1].split('navigace')[0].splitlines()
    assert data[0] == 'Stav: Probíhá plnění smlouvy'
    assert data[1:4] == ['Rok plnění smlouvy','Cena v Kč bez DPH','Cena v Kč vč. DPH']
    assert len(data[4:]) % 3 == 0
    return [(y, net.replace(' ','').replace(',','.'), gross.replace(' ','').replace(',','.'))
            for y, net, gross in zip(data[4::3],data[5::3],data[6::3])]


def workbook(key, saved=False):
    from openpyxl import load_workbook
    with (CACHE/f'BID{key}').open('rb') as f:
        return load_workbook(f, data_only=saved)


def check_sheets():
    assert workbook(333).active['B37'].value == '=I15+C22+C26+E26+C27+E27+C32+C34'
    for k in (334,335,343,344):
        book, values = workbook(k), workbook(k, saved=True)
        s, weekly, monthly = book.worksheets[-3:]
        assert s.title == '8'
        bottom = 13 if k in (334,343) else 14
        assert s[f'F{bottom}'].value == f'=SUM(F9:F{bottom-1})'
        assert s[f'G{bottom}'].value == f'=SUM(G7:G{bottom-1})'
        assert s[f'G{bottom+1}'].value == f'=IMDIV(G{bottom},F{bottom})*1'
        for i in range(7,bottom):
            assert s[f'D{i}'].value == 1 and s[f'E{i}'].value == 0
            assert s[f'F{i}'].value in (f'=MMULT(D{i},E{i})', f'=PRODUCT(D{i}:E{i})')
        # One inspected area, one point on every row. Evaluate the two distinct sum bounds.
        sums = []
        for col in 'FG':
            a,b = map(int,re.findall(r'\d+',s[f'{col}{bottom}'].value))
            sums.append(sum(1 for _ in range(a,b+1)))
        assert sums[1] / sums[0] == (1.5 if bottom==13 else 1.4)
        endings = [14,15,14,17,13,11,11]
        for x,y in [('A','F'),('B','G')]:
            expect = '+'.join(f"'{i}'!{y}{end}" for i,end in enumerate(endings,1))
            assert weekly[x+'3'].value.replace(' ','') == '='+expect
        for num,end in enumerate(endings,1):
            t = book[str(num)]
            for i in range(7,end):
                assert t[f'D{i}'].value == 1 and t[f'E{i}'].value is None
                assert t[f'F{i}'].value == f'=PRODUCT(D{i}:E{i})'
                assert values[str(num)][f'F{i}'].value == 1
        assert values.worksheets[-2]['A3'].value == sum(e-7 for e in endings) == 46
        assert monthly['B8'].value == '=SUM(B3:B7)' and monthly['C8'].value == '=SUM(C3:C7)'
        assert monthly['C9'].value == '=IMDIV(C8,B8)*1'
        assert not any(c.value is not None for row in monthly['B3:C7'] for c in row)
    print('Two consultation and two tender forms matched. Sheet 8 gives 6/4 or 7/5 in the test.')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--raw', action='store_true')
    raw = parser.parse_args().raw
    check_scores()
    with (HERE/'payments.csv').open(encoding='utf-8', newline='') as f:
        saved = list(csv.reader(f))
    assert saved[0] == ['year','net_czk','gross_czk']
    rows = [tuple(row) for row in saved[1:]]
    assert len(rows)==41
    assert Counter(row[0] for row in rows) == {'2022':10,'2023':10,'2024':8,'2025':11,'2026':2}
    assert sum(D(r[1]) for r in rows) == D('21690158.66')
    assert sum(D(r[2]) for r in rows) == D('26244837.81')
    assert [sum(D(r[1]) for r in rows if r[0]==str(y)) for y in range(2022,2027)] == list(
        map(D,'3915808.00 5624261.90 6336240.27 4099225.68 1714622.81'.split()))
    print('University and regional evaluation rules, synthetic bids and 41 payment entries checked.')
    if raw:
        assert rows == paid_rows()
        check_sheets()
        for k, fragment in {224:'100, 127, 2x 130, 2x 150, 180',235:'3.954.411 Kč bez DPH',
                  237:'tyto výsledky za jednotlivá KPI 1-8',238:'23.568.221,26',
                  247:'roční celková cena v Kč',251:'min. ve výši 150,- Kč',
                  252:'3 954 411,00 Kč',256:'25.916.957,95',257:'28.239.527,09',
                  258:'30 918 628,90',329:'o 4 kalendářní dny',341:'pouze pro účely hodnocení'}.items():
            text=' '.join((CACHE/f'BID{k}.txt').read_text(encoding='utf-8').lower().split())
            assert fragment.lower() in text, k


if __name__ == '__main__':
    main()
