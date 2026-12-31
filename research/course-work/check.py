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


def run():
    count = examine()
    terms = load('terms.csv')
    assert set(terms) == {'QCD2', 'QCD3', 'QCD4', 'QCD5'}
    assert all(r['ordinary_hours'] == '40' and r['ordinary_percent'] == '80' for r in terms.values())
    assert {k for k, r in terms.items() if r['excluded_points'] != '5+7'} == {'QCD5'}
    assert terms['QCD5']['excluded_points'] == '6+8'
    assert [terms[k]['charge_cross_refs'] for k in sorted(terms)] == ['7+9', '2+11', '8', '2+12']
    if '--raw' in sys.argv:
        paired_text(terms)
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
    print(count, 'sources, four documents, conflicting references and conditional examples checked.')


if __name__ == '__main__':
    run()
