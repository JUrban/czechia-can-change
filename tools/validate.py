"""Offline publication and aggregate checks. Pass --raw for separate query of public NZIP data."""
import unicodedata, csv, gzip, hashlib, sqlite3, sys, zipfile, re
from collections import defaultdict
from pathlib import Path
from lxml import html

def read(name):
    with open('evidence/'+name+'.csv') as stream: return list(csv.DictReader(stream))
def sha(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
from manifest import manifests
manifests()
import runpy
evidence_hashes={s['id']:s['sha256'] for s in read('sources')}
for folder in ('research/labs','research/tax-amendment','research/clinical-return','research/appeals','research/dissent','research/course-work','research/rotation','research/ward','research/land','research/succession','research/heads','research/procurement','research/orders','research/reentry','research/desks'):
    if folder in ('research/orders','research/reentry','research/desks'):
        runpy.run_path(folder+'/check.py',run_name='__main__')
    elif folder=='research/procurement':
        for script in ('check','profiles','cleaning'):
            runpy.run_path(folder+'/'+script+'.py',run_name='__main__')
    else:
        runpy.run_path(folder+'/check.py')
    assert all(record['sha256']==evidence_hashes[record['id']]
               for record in csv.DictReader(Path(folder+('/sources.csv' if folder=='research/reentry' else '/readings.csv')).open()))
from check_permits import validate as validate_permits
validate_permits('--raw' in sys.argv)
from check_finance import validate
validate(read,'--raw' in sys.argv)
from check_homes import validate as validate_homes
validate_homes(read,'--raw' in sys.argv)
from check_travel import validate as validate_travel
validate_travel(read,'--raw' in sys.argv)
from check_roads import validate as validate_roads
validate_roads(read,'--raw' in sys.argv)
from check_digital import validate as validate_digital
validate_digital(read,'--raw' in sys.argv)
from check_power import validate as validate_power
validate_power(read,'--raw' in sys.argv)
from check_science import validate as validate_science
validate_science(read,'--raw' in sys.argv)
from check_flood import validate as validate_flood
validate_flood(read,'--raw' in sys.argv)
from check_water import validate as validate_water
validate_water(read,'--raw' in sys.argv)
from check_refuse import validate as validate_refuse
validate_refuse(read,'--raw' in sys.argv)
from check_policy import validate as validate_policy
validate_policy(read,'--raw' in sys.argv)
from check_pay import validate as validate_pay
validate_pay(read,'--raw' in sys.argv)
from check_school import validate as validate_school
validate_school(read,"--raw" in sys.argv)
from check_supply import validate as validate_supply
validate_supply(read,"--raw" in sys.argv)
from check_media import validate as validate_media
validate_media(read,"--raw" in sys.argv)
from check_defence import validate as validate_defence
validate_defence(read,"--raw" in sys.argv)
from check_longcare import validate as validate_longcare
validate_longcare(read,"--raw" in sys.argv)
from check_output_gap import validate as validate_gap
validate_gap(read,"--raw" in sys.argv)
from check_offices import validate as validate_offices
validate_offices(read,"--raw" in sys.argv)
from check_reach import validate as validate_reach
validate_reach(read,"--raw" in sys.argv)
from check_sequence import validate as validate_sequence
validate_sequence(read,"--raw" in sys.argv)
from check_care import validate as validate_care
validate_care(read,'--raw' in sys.argv)
wdi=defaultdict(dict)
for r in read('wdi'):
    k=r['country'],r['year']
    assert k not in wdi[r['series']]
    wdi[r['series']][k]=r['value']
for s in read('common-year'):
    data=wdi[s['series']]
    dates=[{year for code,year in data if code==c} for c in ('CZE','NLD','SGP')]
    assert max(set.intersection(*dates))==s['year']
    for c in ('CZE','NLD','SGP'):assert data[c,s['year']]==s[c]
assert len(wdi)==len(read("common-year"))==16
for name,total,hit in [('screening-coverage','population','covered'),('screening-followup','positive','linked_colonoscopy')]:
    aggregates=defaultdict(dict)
    for row in read(name):
        n,y=int(row[total]),int(row[hit])
        assert n>=100 and 0<=y<=n and abs(float(row['crude_pct'])-100*y/n)<.00051
        aggregates[row['year']][row['code']]=(n,y)
    for year,regions in aggregates.items():
        national=regions.pop('CZ')
        assert tuple(map(sum,zip(*regions.values())))==national
for r in read('early-exit'):
    assert abs(float(r['pct'])-100*int(r['early_exit'])/int(r['entrants']))<.00051
assert sum(int(r['units'])*int(r['czk_per_unit']) for r in read('scenario'))==6789000
print("WDI common dates and values, Czech national totals, early exits and cost cross-checks passed.")
if '--raw' in sys.argv:
    for r in read('raw-inputs')+read('sources'):
        assert sha('.cache/'+r['id'])==r['sha256'],r['id']
    db=sqlite3.connect(':memory:')
    db.execute('pragma temp_store=memory')
    db.execute('create table events(k text, y int, region text, event text, week int)')
    with gzip.open('.cache/CZFOLLOWD','rt') as f:
        reader=csv.reader(f)
        next(reader)
        db.executemany('insert into events values(?,?,?,?,?)',((r[0],r[9],r[7],r[1],int(r[12]) if r[1]=='K' else None) for r in reader if int(r[9])>=2010))
    db.execute("""create temp table cases as
    select k,y,max(case when event='T' then region end) as home,
           sum(event='T') as positive, min(week) as firstweek
    from events group by y,k""")
    assert db.execute('select count(*) from cases where positive<>1').fetchone()[0]==0
    rates={(str(y),code):(n,done) for y,code,n,done in db.execute('select y,home,count(*),count(firstweek) from cases group by y,home')}
    for row in read('screening-followup'):
        if int(row['year'])>=2010 and row['code']!='CZ':
            assert rates[row['year'],row['code']]==(int(row['positive']),int(row['linked_colonoscopy']))
    print("Independent SQL replication for all residence groups, 2010-24, passed.")
    print("Year / positive / linked by week 4, 8, 13, six months / latest week")
    for result in db.execute('select y,count(*),sum(firstweek<=4),sum(firstweek<=8),sum(firstweek<=13),count(firstweek),max(firstweek) from cases group by y order by y'):
        entry=next(r for r in read('screening-timing') if int(r['year'])==result[0])
        assert tuple(map(int,entry.values()))==result[:-1]
        print(result)
    db.close()
    # Check manually transcribed education values against text extracted from the OECD PDF tables.
    raw=Path('.cache/PISA.txt').read_text().split('\f')
    for country,row in zip(['Czech Republic','Netherlands*','Singapore'],read('pisa')):
        def fields(page):
            return next(line.strip()[len(country):].split() for line in raw[page+1].splitlines() if line.strip().startswith(country))
        a,b=fields(28),fields(31)
        assert a[:3]==[row['math'],row['reading'],row['science']] and a[-1]==row['below_level2_all_pct']
        assert [b[0],b[1],b[3]]==[row['coverage_index3'],row['math_variance_escs_pct'],row['math_quartile_gap']]
    print("All PISA numeric fields and source file hashes checked.")
    sys.exit()
from pypdf import PdfReader
site=Path('site')
tree=html.parse(str(site/'index.html'))
ids=tree.xpath('//@id')
assert len(ids)==len(set(ids))
elements={n.get('id'):n for n in tree.xpath('//*[@id]')}
destinations=set(elements)
assert destinations==set(ids)
for link in tree.xpath('//a/@href'):
    if link.startswith('#'):assert link[1:] in destinations, link
    elif not link.startswith('https://'):
        path,_,fragment=link.partition('#')
        assert (site/path).is_file()
        if path in ('hodnoceni.html','rating.html','kurz.html','course.html') and fragment:
            assert fragment in html.parse(str(site/path)).xpath('//@id')
for extra_file in ['cash-model.html','clinic.html','grants.html','power.html','selection.html','flood.html','water.html','waste.html','pay.html','care.html','schools.html','housing.html','media.html','defence.html','homecare.html','plan.html','porada.html','lhuta.html','deadline.html','hodnoceni.html','rating.html','kurz.html','course.html','cesta.html','journey.html','svedek.html','witness.html','mez.html','strip.html','nastupci.html','successors.html','paty-tyden.html','week-five.html','soutez.html','bids.html','pytlik.html','orders.html','patek.html','friday.html','dopis.html','letter.html','odmena.html','bonus.html','nabidka.html','offer.html','podil.html','share.html','find.html']:
    calculator=html.parse(str(site/extra_file))
    for link in calculator.xpath('//a/@href'):
        if link.startswith('https://'):continue
        dest,_,anchor=link.partition('#')
        if dest:assert (site/dest).is_file()
        if anchor:assert anchor in (destinations if dest else calculator.xpath('//@id'))
    if extra_file=='find.html':
        import json
        items=json.loads(calculator.getroot().get_element_by_id('items').text)
        assert len(items)==len(list(Path('manuscript').glob('*.md')))+len(read('sources'))+1
        assert all(item[0] in destinations for item in items)
articles=tree.xpath('//article')
# Every opening section must be reachable in both languages and numbered correctly.
from datetime import date
for entry in read('sources'):
    ref=elements['ref-'+entry['id']]
    header=ref.getparent().xpath('./p[@class="muted"]')[0].text_content()
    stamp=entry['retrieved']
    assert stamp in ref.text_content() or date.fromisoformat(stamp).strftime('%d %B %Y') in header, entry['id']
guide=elements['guide']
assert len(guide.xpath('.//div[@class="outline"]//a[b]'))==70
from briefs import papers
all_papers={item[-2] for item in papers}
# Check paired page ranges in README against the actual printed locations.
readme=Path('README.md').read_text()
page_number={a.get('id'):n for n,a in enumerate(articles,1)}
paper_spans=defaultdict(set)
for code,_,_,_,_,name,keys in papers:
    numbers=[page_number['s00'+code+suffix] for suffix in keys]
    assert numbers==list(range(numbers[0],numbers[-1]+1)),name
    paper_spans[keys[0]].add(f'{numbers[0]}–{numbers[-1]}')
listed=0
for paragraph in readme.split('\n\n'):
    ranges=re.findall(r'\b\d+–\d+\b',paragraph)
    if len(ranges)==2 and re.search(r'\bpages?\b',paragraph,re.I):
        assert set(ranges) in paper_spans.values(),ranges
        listed+=1
assert listed>=8
assert f'{len(articles):,}-page edition' in readme
assert f'{len(read("sources")):,} reviewed references' in readme
assert {a.get('href') for a in guide.xpath('.//a[@class="dl"]')}==all_papers
featured=set(elements['start'].xpath('.//a[contains(@href,".pdf")]/@href'))
assert featured=={'nastupci.pdf','successors.pdf','lide.pdf','leaders.pdf','proc-cesko.pdf','why-czechia.pdf'} <= all_papers
for link in guide.xpath('.//div[@class="outline"]//a[b]'):
    assert articles[int(link.xpath('./b')[0].text)-1].get('id')==link.get('href')[1:]
front=[a for a in articles if a.get('id').startswith('s00')]
assert len(front)==878
for lang in 'ce':
    spread=[elements['s00'+lang+'01'+suffix] for suffix in 'ab']
    assert [len(a.xpath('.//tbody/tr')) for a in spread]==[7,7]
    assert all(len(tr.xpath('./td'))==4 and tr.xpath('./td[1]/a') for a in spread for tr in a.xpath('.//tbody/tr'))
for lang in 'ce':
    numbers=[(8*12*4,8*12*4*750),(4*12,4*12*750),(4*8,4*8*750),(96,96*750)]
    numbers.append(tuple(map(sum,zip(*numbers))))
    rows=elements['s00'+lang+'04a1n'].xpath('.//tbody/tr')
    assert [tuple(int(re.sub('[^0-9]','',cell.text_content())) for cell in row.xpath('./td')[1:]) for row in rows]==numbers
    assert len(elements['s00'+lang+'04a1j'].xpath('.//blockquote'))==1
for n,a in enumerate(front):
    k=a.get('id')
    expected=front[(n+len(front)//2)%len(front)]
    assert a.get('lang')==('cs' if k.startswith('s00c') else 'en')
    assert expected.get('id')[4:]==k[4:]
    assert a.xpath('./div[@class="foot"]/a/@href')==['#guide','#'+expected.get('id')]
    assert a.xpath('./div[@class="running"]/a/@href')==['#guide']
for k in ('start','guide','s16b','s16i','s16j','s16k'):
    note=elements[k].text_content()
    assert all(word in note for word in ('josefurban.eu','JUrban/czechia-can-change','OpenAI Codex (AI)','expert review'))
assert 'second AI assistant' in guide.text_content() and not guide.xpath('.//a[@href="#s16i"]')
assert all('Josef Urban' not in a.text_content() and 'Josefa Urbana' not in a.text_content() for a in front)
print('Bilingual outline, language pairs and disclosure locations verified.')
for a in tree.xpath('//div[@class="toc"]/a'):
    target=elements[a.get('href')[1:]]
    toc=a.getparent().getparent().getparent().get('id')
    assert target.xpath('./div[@class="running"]/a/@href')==['#'+toc]
    assert articles[int(a.xpath('./b')[0].text)-1].get('id')==a.get('href')[1:]
pdf=PdfReader('output/pdf/handbook.pdf')
assert len(pdf.pages)==len(articles)
def norm(s):return ''.join(unicodedata.normalize('NFKC',s).split())
for p,article in zip(pdf.pages,articles):
    t=norm(p.extract_text())
    assert norm(article.xpath('.//h1')[0].text_content()) in t
    assert norm(article.xpath('./div[@class="copy"]')[0].text_content())[-32:] in t
    assert not any(c in t for c in ['�','{{','}}'])
from briefs import root
for lang,name in [('c','proc-cesko.pdf'),('e','why-czechia.pdf'),('c','lide.pdf'),('e','leaders.pdf'),('c','rizeni.pdf'),('e','permits.pdf'),('c','tym.pdf'),('e','lab.pdf'),('c','hlasovani.pdf'),('e','vote.pdf'),('c','pacientka.pdf'),('e','patient.pdf'),('c','lhuta.pdf'),('e','deadline.pdf'),('c','hodnoceni.pdf'),('e','rating.pdf'),('c','kurz.pdf'),('e','course.pdf'),('c','cesta.pdf'),('e','journey.pdf'),('c','svedek.pdf'),('e','witness.pdf'),('c','mez.pdf'),('e','strip.pdf'),('c','nastupci.pdf'),('e','successors.pdf'),('c','paty-tyden.pdf'),('e','week-five.pdf'),('c','soutez.pdf'),('e','bids.pdf'),('c','pytlik.pdf'),('e','orders.pdf'),('c','patek.pdf'),('e','friday.pdf'),('c','dopis.pdf'),('e','letter.pdf')]:
    is_leadership=name in ('lide.pdf','leaders.pdf')
    keys=(['04a1']+['04a1'+x for x in 'abcdefghijklmno']) if is_leadership else (['01']+['010'+x for x in 'abcdefghi'])
    if name in ('rizeni.pdf','permits.pdf'):
        keys=['08p1']+['08p1'+x for x in 'abcdefghijk']
        assert len(elements['s00'+lang+'08p1i'].xpath('.//tbody/tr'))==5
        assert len(elements['s00'+lang+'08p1j'].xpath('.//blockquote'))==1
    if name in ('tym.pdf','lab.pdf'):
        keys=['10l1']+['10l1'+x for x in 'abcdefghijklmnopq']
        for suffix,count in [('h',4),('i',3),('n',2),('o',5)]:
            assert len(elements['s00'+lang+'10l1'+suffix].xpath('.//tbody/tr'))==count
        assert len(elements['s00'+lang+'10l1p'].xpath('.//blockquote'))==1
    if name in ('dopis.pdf','letter.pdf'):
        keys=['08s1']+['08s1'+x for x in 'abcdefghijklmnopqrstuvw']
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert {r['id'] for r in csv.DictReader(Path('research/desks/readings.csv').open())} == used
        def letter_table(x):
            return elements['s00'+lang+'08s1'+x].xpath('.//tbody/tr')
        assert [len(letter_table(x)) for x in 'dght']==[2,3,2,3]
        assert [int(r.xpath('./td')[-1].text_content()) for r in letter_table('h')]==[19,16]
        assert [int(r.xpath('./td')[-1].text_content()) for r in letter_table('t')]==[585,325,0]
    if name in ('patek.pdf','friday.pdf'):
        keys=['04r1']+['04r1'+x for x in 'abcdefghijklmnopqrstuvw']
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert {r['id'] for r in csv.DictReader(Path('research/reentry/sources.csv').open())} == used
        def friday_rows(x):
            return elements['s00'+lang+'04r1'+x].xpath('.//tbody/tr')
        assert [len(friday_rows(x)) for x in 'begijmnqt']==[2,4,2,3,4,2,3,4,2]
        def counts_for(x):
            return [[int(re.sub('[^0-9]','',c.text_content())) for c in row.xpath('./td')[1:]] for row in friday_rows(x)]
        assert counts_for('e')==[[93,27,17,137],[92,12,17,121],[1,4,0,5],[0,11,0,11]]
        assert counts_for('m')==[[2600,13010,15610],[0,15610,15610]]
    if name in ('pytlik.pdf','orders.pdf'):
        keys=['01v1']+['01v1'+x for x in 'abcdefghijklmnopqrstuvw']
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert {r['id'] for r in csv.DictReader(Path('research/orders/readings.csv').open())} == used
        def order_table(x):
            return elements['s00'+lang+'01v1'+x].xpath('.//tbody/tr')
        assert [len(order_table(x)) for x in 'hijklmnov']==[3,2,4,2,3,0,3,4,2]
        counts=list(csv.DictReader(Path('research/orders/counts.csv').open()))
        for r,q in zip(order_table('j'),[counts[k] for k in (0,1,3,4)],strict=True):
            assert [int(cell.text_content()) for cell in r.xpath('./td')[1:]]==[
                int(q['observed']), int(q['490_to_lt500']), int(q['740_to_lt750'])+int(q['at_750'])]
        assert [int(re.sub('[^0-9]','',row.xpath('./td')[-1].text_content())) for row in order_table('n')]==[225000,450000,650000]
        assert [int(re.sub('[^0-9]','',row.xpath('./td')[-1].text_content())) for row in order_table('o')]==[11322334674,8491751007,3930328682,4561422325]
    if name in ('soutez.pdf','bids.pdf'):
        keys=['04p1']+['04p1'+x for x in 'abcdefghijklmnopqrstuvw']
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert {r['id'] for r in csv.DictReader(Path('research/procurement/readings.csv').open())} == used
        def purchase_rows(x):
            return elements['s00'+lang+'04p1'+x].xpath('.//tbody/tr')
        assert [len(purchase_rows(x)) for x in 'fknqt']==[3,4,6,4,2]
        categories=list(csv.DictReader(Path('research/procurement/categories.csv').open()))
        for i,row in enumerate(purchase_rows('n')):
            records=[r for r in categories if (str(2021+i) in r['purchase'] if i else r['purchase']=='I.')]
            assert [int(cell.text_content()) for cell in row.xpath('./td')[1:3]]==[len(records),sum(r['status']=='Zadaná' for r in records)]
            assert {a.get('href')[5:] for a in row.xpath('.//a')}=={r['source'] for r in records}
        assert [int(re.sub('[^0-9]','',row.xpath('./td')[-1].text_content())) for row in purchase_rows('q')]==[9636,9236,9601,9600]
    if name in ('paty-tyden.pdf','week-five.pdf'):
        keys=['09r1']+['09r1'+x for x in 'abcdefghijklmnopqrs']
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert {r['id'] for r in csv.DictReader(Path('research/heads/readings.csv').open())} == used
        def head_rows(suffix):
            return elements['s00'+lang+'09r1'+suffix].xpath('.//tbody/tr')
        assert [len(head_rows(x)) for x in 'bdhkm']==[3,5,4,7,3]
        assert [tuple(int(re.sub('[^0-9]','',cell.text_content())) for cell in row.xpath('./td')[1:]) for row in head_rows('d')[-2:]]==[(116,72),(81200,50400)]
        assert [int(r.xpath('./td')[-1].text_content()) for r in head_rows('h')]==[12,10,16,22]
    if name in ('nastupci.pdf','successors.pdf'):
        keys=['04c1']+['04c1'+x for x in 'abcdefghi']
        def succession_rows(x):
            return elements['s00'+lang+'04c1'+x].xpath('.//tbody/tr')
        assert len(succession_rows('a'))==len(succession_rows('b'))==3
        assert [tuple(int(re.sub('[^0-9]','',cell.text_content())) for cell in row.xpath('./td')[1:]) for row in succession_rows('g')]==[(600,450000),(120,90000),(320,240000),(560,420000),(1600,1200000)]
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert {r['id'] for r in csv.DictReader(Path('research/succession/readings.csv').open())}-{'LTD1','LTJ15'} <= used
        for suffix,key in [('e','LTJ15'),('g','LTD1')]:
            assert elements['s00'+lang+'010'+suffix].xpath(f'.//a[@href="#ref-{key}"]')
    if name in ('mez.pdf','strip.pdf'):
        keys=['07p1']+['07p1'+x for x in 'abcdefghijklmnopqrstuvw']
        def land_rows(x):
            return elements['s00'+lang+'07p1'+x].xpath('.//tbody/tr')
        for suffix,count in [('b',4),('d',4),('i',2),('j',2),('m',4),('o',3),('q',2),('t',3),('u',2),('w',4)]:
            assert len(land_rows(suffix))==count,(lang,suffix)
        for suffix in ('','n'):
            assert len(elements['s00'+lang+'07p1'+suffix].xpath('.//blockquote'))==1
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert used=={r['id'] for r in csv.DictReader(Path('research/land/readings.csv').open())}|{'HCZKS','HCZOB','CZPROCED'}
        def integers(x):
            return [tuple(int(re.sub('[^0-9]','',cell.text_content())) for cell in row.xpath('./td')[1:]) for row in land_rows(x)]
        assert integers('w')==[(n,n*750) for n in (12,8,4,24)]
        assert integers('o')==[(0,0,0),(180000,0,180000),(0,165000,15000)]
        assert [tuple(int(c.text_content()) for c in row.xpath('./td')[1:5]) for row in land_rows('m')]==[(2,1,1,4),(2,2,1,5),(3,1,1,5),(3,0,3,6)]
    if name in ('svedek.pdf','witness.pdf'):
        keys=['06p1']+['06p1'+x for x in 'abcdefghijklmnopqrstuvw']
        for suffix,count in [('e',4),('f',4),('g',2),('k',3),('t',2),('w',3)]:
            assert len(elements['s00'+lang+'06p1'+suffix].xpath('.//tbody/tr'))==count
        for suffix in ('','q','v'):
            assert len(elements['s00'+lang+'06p1'+suffix].xpath('.//blockquote'))==1
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert used=={r['id'] for r in csv.DictReader(Path('research/ward/readings.csv').open())}|{'LTHOSP'}
        costs=elements['s00'+lang+'06p1w'].xpath('.//tbody/tr')
        assert [tuple(int(re.sub('[^0-9]','',cell.text_content())) for cell in row.xpath('./td')[1:]) for row in costs]==[(n,n*750) for n in (24,16,40)]
        waits=elements['s00'+lang+'06p1t'].xpath('.//tbody/tr')
        assert [[int(c.text_content()) for c in row.xpath('./td')[1:]] for row in waits]==[[108,184,93,91],[14,262,216,46]]
    if name in ('cesta.pdf','journey.pdf'):
        keys=['10t1']+['10t1'+x for x in 'abcdefghijklmnopqrs']
        for suffix,count in [('a',3),('d',3),('j',2),('n',3),('s',4)]:
            assert len(elements['s00'+lang+'10t1'+suffix].xpath('.//tbody/tr'))==count
        assert len(elements['s00'+lang+'10t1p'].xpath('.//blockquote'))==1
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert all(r['id'] in used for r in csv.DictReader(Path('research/rotation/readings.csv').open()))
        assert {'CZPROCED','TZH','OFL197','CZP'} <= used
        hrs=[16,4*12,16]
        costs=elements['s00'+lang+'10t1s'].xpath('.//tbody/tr')
        assert [tuple(int(re.sub('[^0-9]','',cell.text_content())) for cell in row.xpath('./td')[1:]) for row in costs]==[(n,n*750) for n in [*hrs,sum(hrs)]]
    if name in ('kurz.pdf','course.pdf'):
        keys=['09t1']+['09t1'+x for x in 'abcdefghijklmnopqrs']
        for suffix,count in [('a',3),('b',3),('c',2),('q',6)]:
            assert len(elements['s00'+lang+'09t1'+suffix].xpath('.//tbody/tr'))==count
        assert len(elements['s00'+lang+'09t1p'].xpath('.//blockquote'))==1
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert all(r['id'] in used for r in csv.DictReader(Path('research/course-work/readings.csv').open()))
    if name in ('hodnoceni.pdf','rating.pdf'):
        keys=['04b1']+['04b1'+x for x in 'abcdefghijklmnopqrs']
        for suffix,count in [('a',5),('g',3),('k',3),('p',3),('s',3)]:
            assert len(elements['s00'+lang+'04b1'+suffix].xpath('.//tbody/tr'))==count
        assert len(elements['s00'+lang+'04b1o'].xpath('.//blockquote'))==1
        used={c.get('href')[5:] for suffix in keys for c in elements['s00'+lang+suffix].xpath('.//a[@class="cite"]')}
        assert all(r['id'] in used for r in csv.DictReader(Path('research/dissent/readings.csv').open()))
    if name in ('lhuta.pdf','deadline.pdf'):
        keys=['04j1']+['04j1'+x for x in 'abcdefghijklmnopq']
        for suffix,count in [('a',3),('d',3),('n',1),('p',1)]:
            query='.//tbody/tr' if suffix in 'ad' else './/blockquote'
            assert len(elements['s00'+lang+'04j1'+suffix].xpath(query))==count
        assert [int(r.xpath('./td')[1].text_content()) for r in elements['s00'+lang+'04j1a'].xpath('.//tbody/tr')]==[18,12,9]
    if name in ('pacientka.pdf','patient.pdf'):
        keys=['06f1']+['06f1'+x for x in 'abcdefghijklmnopq']
        for suffix,count in [('c',3),('e',4),('g',4),('i',5),('n',4),('o',5)]:
            assert len(elements['s00'+lang+'06f1'+suffix].xpath('.//tbody/tr'))==count
        assert len(elements['s00'+lang+'06f1p'].xpath('.//blockquote'))==1
        table = elements['s00'+lang+'06f1i'].xpath('.//tbody/tr')
        for tr,values in zip(table,[(54,25000,0),(57,40000,0),(59,50000,0),(60,40000,40000),(61,40000,40000)]):
            assert tuple(int(re.sub('[^0-9]','',c.text_content())) for c in tr.xpath('./td'))==values
    if name in ('hlasovani.pdf','vote.pdf'):
        keys=['03d1']+['03d1'+x for x in 'abcdefghijklmnopq']
        for suffix,count in [('a',4),('c',5),('e',4),('g',7),('h',3),('n',5),('o',4)]:
            assert len(elements['s00'+lang+'03d1'+suffix].xpath('.//tbody/tr'))==count
        assert len(elements['s00'+lang+'03d1o'].xpath('.//blockquote'))==1
    assert sha(site/name)==sha(Path('output/pdf')/name)
    for landing in (pdf.pages[:2] if name in featured else [pdf.pages[1]]):
        assert root+name in {r.get_object().get('/A',{}).get('/URI') for r in landing['/Annots']}
    for suffix in 'acegh':
        assert len(elements['s00'+lang+'010'+suffix].xpath('.//blockquote'))==1
    for suffix in 'bdf':
        assert elements['s00'+lang+'010'+suffix].xpath('.//h2')
    short=PdfReader(site/name)
    assert len(short.pages)==len(keys)
    for page,suf in zip(short.pages,keys):
        a=elements['s00'+lang+suf]
        t=norm(page.extract_text())
        assert norm(a.xpath('.//h1')[0].text_content()) in t
        assert norm(a.xpath('./div[@class="copy"]')[0].text_content())[-32:] in t
        assert '�' not in t and 'OpenAICodex(AI)' in t
        targets={str(ref.get_object()['/A']['/URI']) for ref in page['/Annots']}
        if name in ('paty-tyden.pdf','week-five.pdf','soutez.pdf','bids.pdf','pytlik.pdf','orders.pdf','patek.pdf','friday.pdf','dopis.pdf','letter.pdf'):
            exercise=root+name[:-3]+'html'
            assert exercise in targets
            targets.remove(exercise)
        assert all(dest==root or (dest.startswith(root+'#') and dest.split('#')[1] in destinations) for dest in targets),targets
        assert all(root+href in targets for href in a.xpath('./div[@class="copy"]//a/@href')),targets
    print(name,'text and all public destinations verified')
assert sha(site/'handbook.pdf')==sha('output/pdf/handbook.pdf')
for zfile in ['output/github-pages.zip','site/data.zip']:
    with zipfile.ZipFile(zfile) as z:
        assert z.testzip()==None
        if zfile=='output/github-pages.zip':
            expected={p.relative_to(site).as_posix() for p in site.rglob('*') if p.is_file()}
            assert 'data.zip' in expected and '.nojekyll' in expected
            assert len(z.namelist())==len(expected) and set(z.namelist())==expected,expected.symmetric_difference(z.namelist())
        for path in [*Path('research/defence').iterdir(),*Path('research/longcare').iterdir(),*Path('research/sequence').iterdir(),*Path('research/officials').iterdir(),*Path('research/causes').iterdir(),*Path('research/leadership').iterdir(),*Path('research/permit-decisions').iterdir(),*Path('research/procurement').glob('*.md'),*Path('research/procurement').glob('*.csv'),*Path('research/desks').glob('*.md'),*Path('research/desks').glob('*.csv'),*Path('research/reentry').glob('*.md'),*Path('research/reentry').glob('*.csv'),*Path('research/orders').glob('*.md'),*Path('research/orders').glob('*.csv'),*Path('research/heads').glob('*.md'),*Path('research/heads').glob('*.csv'),*Path('research/succession').glob('*.md'),*Path('research/succession').glob('*.csv'),*Path('research/land').glob('*.md'),*Path('research/land').glob('*.csv'),*Path('research/ward').glob('*.md'),*Path('research/ward').glob('*.csv'),*Path('research/rotation').glob('*.md'),*Path('research/rotation').glob('*.csv'),*Path('research/course-work').glob('*.md'),*Path('research/course-work').glob('*.csv'),*Path('research/dissent').glob('*.md'),*Path('research/dissent').glob('*.csv'),*Path('research/appeals').glob('*.md'),*Path('research/appeals').glob('*.csv'),*Path('research/clinical-return').glob('*.md'),*Path('research/clinical-return').glob('*.csv'),*Path('research/tax-amendment').glob('*.md'),*Path('research/tax-amendment').glob('*.csv'),*Path('research/labs').glob('*.md'),*Path('research/labs').glob('*.csv'),Path('research/mechanisms.md')]:
            if path.is_file():assert z.read(str(path))==path.read_bytes()
        for file in z.namelist():
            assert z.read(file)==(site/file).read_bytes()
print(len(articles),"page texts, HTML destinations, PDF identity and archive contents checked.")
