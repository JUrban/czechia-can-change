"""Independent aggregate reproduction, with optional read-only checks of original workbooks."""
from collections import defaultdict, Counter
from fractions import Fraction
from pathlib import Path
import csv, sqlite3, zipfile, re
from lxml import etree

def raw_sheet(name):
    # Parse the stored worksheet cells directly, without OpenPyXL.
    def string(cell):return ''.join(cell.itertext()).replace('_x000D_','\r')
    with zipfile.ZipFile('.cache/'+name) as z:
        ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
        ss=[string(x) for x in etree.fromstring(z.read('xl/sharedStrings.xml'))]
        with z.open('xl/worksheets/sheet1.xml') as f:
            for _,r in etree.iterparse(f,events=('end',),tag=ns+'row'):
                cells={}
                for c in r:
                    key=re.match('[A-Z]+',c.get('r'))[0]
                    if key not in fields: continue
                    v=c.findtext(ns+'v')
                    if v is not None:cells[key]=ss[int(v)] if c.get('t')=='s' else v
                r.clear()
                if cells and cells.get('A')!='ID_SOF':yield cells

fields=dict(zip('A F G I K L M O P Q R S V W Y Z AA AB AD AF AH AI AJ AO'.split(),
                'id_sof redizo school town area region district orp orp_name founder_code founder grade route type kkov subject focus form shortened places apps admitted first first_admitted'.split(),strict=True))
for i in ('CJ','CK','CL','CM'):fields[i]='refusal'

def originals(read,records):
    # In the results, CJ:CM are columns 88 to 91. In application versions AI holds first priority.
    db={r['id_sof']:r for r in records}
    for n in ('1','2'):
        ids={k for k,r in db.items() if r['round']==n}
        for kind in ('CAP','APP','RES'):
            seen=set()
            for item in raw_sheet('EDCZ'+kind+n):
                k=item['A']
                if kind=='CAP' and 'AF' not in item:continue
                assert k not in seen and k in ids
                seen.add(k)
                r=db[k]
                assert item['AF']==r['places']
                if kind=='APP':
                    assert [item.get(x,'') for x in ('AH','AI')]==[r['early_apps'],r['early_first']]
                if kind!='RES': continue
                for j,col in fields.items():
                    if col=='refusal': continue
                    raw=item.get(j,'')
                    if j=='AA':raw=raw.strip()
                    assert raw==r[col],(k,col,raw,r[col])
                if r['apps']:
                    assert int(r['residual'])==sum(int(item[t]) for t in ('CJ','CK','CL','CM','AI'))-int(item['AH'])
            assert seen==ids
    totals=defaultdict(Counter)
    for year,key in [(2024,'EDCZ24'),(2025,'EDCZ25'),(2026,'EDCZRES1')]:
        for row in raw_sheet(key):
            if row['AB']!='den' or row['V']=='NAS' or row['AD']!='ne':continue
            for area in ('CZ',row['K']):
                for sector in ('all',row['R']):
                    t=totals[str(year),area,sector,row['S'],row['V']]
                    cap=int(row['AF'])
                    t.update(programmes=1,places=cap)
                    if 'AH' not in row:
                        t.update(blank=1,unobserved=cap)
                    else:
                        diff=int(row['AJ'])-cap
                        gap=cap-int(row['AI'])
                        t.update(observed=cap,first=int(row['AJ']),first_admitted=int(row['AO']),
                                 admitted=int(row['AI']),apps=int(row['AH']),spare=max(0,-diff),
                                 excess=max(0,diff),under=max(0,gap),over=max(0,-gap))
    for item in read('school-trend'):
        key=tuple(item[k] for k in ('year','area','sector','grade','route'))
        group=totals.pop(key)
        for k in list(item)[5:]:assert int(item[k])==group[k],(key,k,item[k],group[k])
    assert not totals
    txt=Path('.cache/EDP25.txt').read_text().split('\f')
    for item in read('school-pisa25'):
        def line(i):return next(s.split()[1:] for s in txt[i-1].splitlines() if s.split()[:1]==[item['system']])
        assert line(30)+line(33)[:6]+line(40)[1:3]==list(item.values())[1:18]
    t=Path('.cache/EDCZUC.txt').read_text()
    assert '55 280' in t and '58 434' in t
    print('All eight Cermat workbooks, historical groups and PISA snapshot values match original data.')

def validate(read,raw):
    records=read('school-choices')
    assert len(records)==len({r['id_sof'] for r in records})==9075
    assert Counter(r['round'] for r in records)=={'1':6368,'2':2707}
    db=sqlite3.connect(':memory:')
    cols=list(records[0])
    db.execute('create table s('+','.join('"'+c+'"' for c in cols)+')')
    db.executemany('insert into s values('+','.join('?'*len(cols))+')',[[v or None for v in r.values()] for r in records])
    for r in records:
        assert int(r['sample'])==int(r['form']=='den' and r['shortened']=='ne' and r['route']!='NAS')
        if not r['apps']:
            assert not r['admitted'] and not r['first'] and not r['residual']
            continue
        assert int(r['apps'])>=int(r['admitted'])>=int(r['first_admitted'])
        assert int(r['apps'])>=int(r['first'])>=int(r['first_admitted'])
    for name in ('routes','regions','owners','orp'):
        data=read('school-'+name)
        keys=list(data[0])[:-15]
        prefix=','.join(keys)
        query=f"""select {prefix},count(*),sum(places),sum(apps is null),sum(iif(apps is null,places,0)),
          sum(iif(apps is not null,places,0)),sum(apps),sum(first),sum(admitted),sum(first_admitted),
          sum(max(first-places,0)),sum(max(places-first,0)),sum(max(places-admitted,0)),
          sum(max(admitted-places,0)),sum(residual!='0'),sum(residual) from s where sample='1' group by {prefix}"""
        actual={row[:len(keys)]:tuple(int(v or 0)for v in row[len(keys):])for row in db.execute(query)}
        for r in data:
            assert actual.pop(tuple(r[k] for k in keys))==tuple(map(int,list(r.values())[len(keys):])),r
        assert not actual
    pools=read('school-pools')
    assert len(pools)==160
    for r in pools:
        group=r['geography']
        assert group in ['id_sof','orp','district','area','national']
        clause=("group by 'CZ'" if group=='national' else 'group by '+group)+(',founder' if int(r['by_founder']) else '')
        rows=list(db.execute("select sum(first)-sum(places) from s where sample='1' and round=? and route=? and apps is not null "+clause,(r['round'],r['route'])))
        assert (len(rows),sum(max(0,x) for x, in rows),sum(max(0,-x) for x, in rows))==tuple(int(r[k])for k in ('pools','excess','spare'))
    assert [r['gap_change_sig']for r in read('school-pisa25')]==['1','0','1']
    costs=read('school-staff')
    assert len(costs)==216
    for r in costs:
        trial=r['test']=='maths'
        i=lambda c:int(r[c])
        assert (i('monthly_pay'),i('weekly_load'))==((55280,22) if trial else (58434,21))
        fraction=Fraction(i('schools')*i('year')*i('periods')*(100+i('extra_pct')),i('weekly_load')*100)
        pay=fraction*i('monthly_pay')*12*1338*(100+i('pay_increase_pct'))/100000
        assert i('payroll')==int(pay+Fraction(1,2))
        assert abs(Fraction(r['fte'])-fraction)<=Fraction(1,20000)
        if trial:
            assert i('trial_total')==i('payroll')+20000*i('schools')+240000
        else: assert not r['trial_total']
    if raw:originals(read,records)
    print('Verified 9,075 programme rows, 160 geographical comparisons and 216 teaching cost scenarios.')
