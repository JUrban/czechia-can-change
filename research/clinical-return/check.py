"""Reproduce the published margins without generating any data about individuals."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import csv
import sys

here = Path(__file__).resolve().parent
cache = Path('.cache')
rows = list(csv.DictReader((here/'readings.csv').open()))
assert len({r['id'] for r in rows}) == len(rows)
assert all(len(r['sha256'])==64 for r in rows)

# CZMP p. 19 and figure 55 on p. 58, read from the chart. Page 49 gives
# the whole arm and page 53 the counts seen by project gastroenterologists.
positive_A, attended_A, claimed_A = 7,1,5
positive, agreed, declined, attended = 161,134,27,79
linked, claimed = 143,102
assert 1473+70==1543==1860-317
assert 1473-4==1469==1326+linked
assert 11+claimed+61==174
assert round(100*claimed/linked,1)==71.3
assert agreed+declined==positive
assert attended<=agreed and claimed<=linked<=positive
assert positive-linked==18
assert linked-claimed==41

# In a population of n, the overlap of groups of sizes a and b must
# lie between max(0,a+b-n) and min(a,b), including the boundaries.
def overlap(n,a,b):
    return max(0,a+b-n),min(a,b)

assert overlap(positive_A,positive_A-attended_A,claimed_A)==(4,5)
assert overlap(positive,agreed,linked-claimed)==(14,41)
assert overlap(positive,positive-attended,claimed)==(23,82)
print('Czech pilot. Published margins and set bounds checked.')

if '--raw' in sys.argv:
    def source(k):
        return ' '.join((cache/(k+'.txt')).read_text().split())
    ledger = {r['id']:r['sha256'] for r in csv.DictReader(open('evidence/sources.csv'))}
    for r in rows:
        k = r['id']
        assert sha256((cache/k).read_bytes()).hexdigest()==r['sha256'],k
        if k in ledger:
            assert ledger[k]==r['sha256'],k
    for k in ('CZMP','CZFOLLOW'):
        assert sha256((cache/k).read_bytes()).hexdigest()==ledger[k]
    for k in ('HFC25','HFC26'):
        assert 'zhodnotí nejpozději do 6 měsíců účast pacienta na navazujícím vyšetření a jeho závěr' in source(k)
    assert 'zhodnotí nejpozději do 6 měsíců účast pacienta' not in source('HFC24')
    assert 'účinnosti dnem 1. 1. 2027' in source('HFC26')
    assert '15403, 15404, 15101, 15103, 15105, 15107' in source('CZFOLLOW')
    text = source('HFC26').split('nahrazují výkon 15404:',1)[1].split('Čl. 6',1)[0]
    for code in ('15405','15407','15415','15417'):
        assert code in text
    assert 'Bez nastavení pojišťoven' in source('HFCRC')
    assert 'potvrzena, nebo zamítnuta a pacientovi je odeslán email' in source('HFCRU')
    assert 'mám žádanku od praktického lékaře' in source('HFCLO')
    with ZipFile(cache/'HFCLDOC') as z:
        form = ''.join(ET.fromstring(z.read('word/document.xml')).itertext())
        assert 'Po podání analgosedace je potřeba odcházet s doprovodem' in form
    report=source('CZMP')
    for s in ('ze 7 pacientů s pozitivním výsledkem TOKS mělo 5 pacientů',
              'odmítlo 27 (16,8 %) pacientů, 134 (83,2 %)', 'dostavilo 79 (59,0 %)',
              'v NRHZS', '71,3 %', '182 dní', '1 543 pacientů'):
        assert s in report,s
    print('Original sources, programme language, local booking and pilot text checked. Figure 55 uses manual transcription.')

# Dutch monitor 2025, pp. 5–6 and Singapore discussion exercise.
assert round(61456 / 72860 * 100,1)==84.3
assert round(1432 / 72860 * 100,1)==2.0
assert 72860-61456==11404
assert 200+194==394 and round(394/824*100,1)==47.8
assert 600*10*60==36*10000 and 400*10*80==32*10000
assert 450*10*80==36*10000
if '--raw' in sys.argv:
    import json
    for t in ('72.860 personen','61.456 personen','84,3%','1.432 personen','94,1%','5,5%', '86,2%','1 juli 2026'):
        assert t in source('HFN25'),t
    for t in ('binnen één week','na zes weken alleen','nog dezelfde dag actief benaderen','landelijk vanuit het informatiesysteem gepland'):
        assert t in source('HFN15'),t
    assert 'geen contract heeft' in source('HFNK')
    assert all(t in source('HFNQ') for t in ('The 17 participants','(R05)','(R13)'))
    assert '21 July 2025' in source('HFSAM')
    assert 'Ho Kheng Tiong' in source('HFSLH') and 'Daniel Yao' in source('HFSLY')
    assert '$0, $2 or $5' in source('HFSCP')
    assert 'one follow-up consultation' in source('HFSHP')
    assert all(t in source('HFSQ') for t in ('394 out of 824','(N = 200)','(N = 194)','up to 3 days'))
    article=json.loads((cache/'HFSVQ').read_text())['resultList']['result'][0]
    assert article['doi']=='10.1001/jamainternmed.2026.4827'
    abstract=' '.join(article['abstractText'].split())
    for item in ('21 studies','19 613','1.24','1.15-1.33','57.1','1.68','1.09-2.60','91.9'):
        assert item in abstract,item
print('Dutch programme, Singapore study margins and teaching illustration checked.')

# Article V.3, interpretation using whole percentage points.
def rate(previous,current,new=False,ceiling=False):
    if current >= (30 if new else 60):
        return 40
    gain=current-previous
    if new or gain<5:
        return 0
    return min(40,5*gain) if ceiling else 5*gain

cases=(53,54,57,58,59,60,61)
for prior,want in [(49,[0,25,40,45,50,40,40]), (55,[0,0,0,0,0,40,40])]:
    assert [rate(prior,v) for v in cases]==want
assert rate(0,29,new=True)==0 and rate(0,30,new=True)==40
for prior in range(101):
    assert all(rate(prior,x,ceiling=True)<=rate(prior,x+1,ceiling=True) for x in range(100))
    assert (rate(prior,59)>rate(prior,60)) == (prior<=50)

if '--raw' in sys.argv:
    import re
    article=source('HFCGYP').split('3. Bonifikace za účast pojištěnek',1)[1].split('Článek VI.',1)[0]
    for t in ('od 45 let','74 let + 364 dní','40 Kč','od 1. 1. 2017','15120 nebo 15121','15403, 15404',
              'alespoň 60 %','výši 30 %','není splněna podmínka','alespoň o 5 procentních bodů','5 Kč za každý dosažený procentní bod'):
        assert t in article,t
    for t in ('10 %','50 let (včetně)','20%','15403, 15404'):
        assert t in source('HFCGPC'),t
    def codes(k):
        return {s[:5]:' '.join(s.split()) for s in (cache/(k+'.txt')).read_text().splitlines() if re.match(r'^1[0-9]{4}\s+',s)}
    for k in ('HFC41A','HFC80A','HFC16','HFC31','HFC49','HFC83','HFC84'):
        assert 'NEÚPLNÁ (NEBO SIGMOIDEOSKOPIE)' in codes(k)['15403']
    dec,jan=codes('HFC83'),codes('HFC84')
    assert dec['15118'].endswith(' 278') and jan['15118'].endswith(' 285')
    assert '15404' in dec and '15404' not in jan
    for t in ('15405','15407','15415','15417'):
        assert t in jan and t not in dec
    # Compare public listings locally without storing telephone numbers in Git.
    def contact(k):
        return re.search(r'Tel. \+420 (\d{3} \d{3} \d{3})',source(k))[1]
    assert contact('HFCKV') in source('HFCKVP')
    assert contact('HFCLB') in source('HFCLO').split('Recepce:')[1]
    assert contact('HFCCH') != source('HFCCHP').split('Objednat se můžete na telefonním čísle: ')[1][:11]
    assert 'každý pacient starší 50 let' in source('HFCCHP')
print('VZP specimen examples and prospective ceiling checked for all integer coverage levels.')
