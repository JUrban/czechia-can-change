"""Reconcile each cadastral table and check all published increments without assuming a productivity effect."""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
import io, zipfile

def validate(read,raw):
    from openpyxl import load_workbook
    c=read('office-cumulative')
    heads=list(c[0])[6:]
    assert len(c)==562 and len(heads)==13
    inc=read('office-increments')
    assert len(inc)==558
    assert len({(r['year'],r['quarter'],r['authority'],r['office']) for r in inc})==558
    for yr,expected in [(2025,[184526,391286,598512]),(2026,[196727,416040,620002])]:
        for quarter,nat in enumerate(expected,1):
            t=[r for r in c if int(r['year'])==yr and int(r['to_quarter'])==quarter]
            assert len(t)==len(set(r['office'] for r in t))==(93 if yr==2026 and quarter>=2 else 94)
            assert sum(int(r['proceedings']) for r in t)==nat
            if raw:
                if yr==2025:
                    with zipfile.ZipFile('.cache/OFCUY') as z:
                        name=next(m for m in z.namelist() if m.endswith('-V.xlsx') and m.split('-')[2][:-1]==str(123)[:quarter])
                        b=z.read(name)
                else:
                    b=Path('.cache/'+['OFCUQ1','OFCUQ2','OFCUQ'][quarter-1]).read_bytes()
                ws=load_workbook(io.BytesIO(b),data_only=True).active
                assert ws['C19'].value==nat
                for r in t:
                    i=int(r['row'])
                    assert [ws.cell(i,a).value for a in [1,2]]==[r['authority'],r['office']]
                    for col,key in enumerate(heads,3):
                        assert int(r[key])==(ws.cell(i,col).value or 0)
                for col,key in enumerate(heads,3):
                    for i in range(5,19):
                        authority=ws.cell(i,1).value
                        assert sum(int(r[key]) for r in t if r['authority']==authority)==(ws.cell(i,col).value or 0),(yr,quarter,key,authority)
            for k in heads[:4]:
                totals=defaultdict(int)
                for r in inc:
                    if int(r['year'])==yr and int(r['quarter'])<=quarter:
                        assert int(r[k])>=0
                        totals[r['authority'],r['office']]+=int(r[k])
                merged=0
                for r in t:
                    if r['office'] in ('Velké Meziříčí','Žďár nad Sázavou'):
                        merged+=int(r[k])
                    else:
                        assert totals.pop((r['authority'],r['office']))==int(r[k])
                assert totals=={('Vysočina','Žďár + Velké Meziříčí'):merged}
    assert [int(r['proceedings']) for r in inc if '+' in r['office']]==[1855,2200,2010,2201,2339,2069]
    costs=read('office-costs')
    assert [int(r['total_czk']) for r in costs]==[60000,60000,360000,9633600,16056000,96336000,8670240]
    for r in costs:
        assert Decimal(r['employer_multiplier'])*int(r['unit_czk'])*int(r['units'])*int(r['months'])==int(r['total_czk'])
    print('Checked 562 original office rows, 558 area-quarters and seven staffing examples.')
