"""Independent arithmetic and source checks for the housing material."""
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
import json
from project import model

def validate(read, raw):
    eu=read('housing-eu')
    assert len(eu)==2928
    rates={(r['source'],r['country'],r['year'],r['tenure']):D(r['value'])
           for r in eu if r['income']==r['age']==r['household']=='TOTAL' and r['unit']=='PC'}
    by_tenure=read('tenure-mix')
    assert len(by_tenure)==48
    for r in by_tenure:
        y=r['year']
        categories=('OWN_L','OWN_NL','RENT_MKT','RENT_FR')
        weights=[rates['EUHTEN',r['shares_from'],y,t] for t in categories]
        assert abs(sum(weights)-100)<=D('0.2')
        burden=sum(rates['EUHT',r['rates_from'],y,t]*w for t,w in zip(categories,weights))/sum(weights)
        assert abs(burden-D(r['derived_pct']))<=D('0.000005')
        if r['reported_pct']:
            assert abs(burden-D(r['reported_pct']))<D('0.1')
    assert [D(r['derived_pct']) for r in by_tenure[-4:]]==list(map(D,'8.2069 6.291 10.0707 6.4517'.split()))
    s={(r['source'],r['measure']):D(r['value']) for r in read('sg-households') if r['year']=='2025'}
    n=s['SGSTO','Resident Households']
    assert n==s['SGHDBT','Resident Households']==1487100
    assert round(100*s['SGSTO','Owner-Occupied']/n,1)==s['SGSTO','Proportion Of Owner-Occupied Resident Households']==D('91.2')
    assert round(100*s['SGHDBT','Total HDB Dwellings']/n,1)==D('77.2')
    assert s['SGSTO','Total HDB Dwellings']==D('92.3')
    by_month=defaultdict(dict)
    for r in read('construction-ytd'):
        by_month[int(r['year']),int(r['through_month'])][r['region']]=tuple(map(int,[r['started'],r['completed_office']]))
    assert len(by_month)==22
    for row in by_month.values():
        assert len(row)==16
        totals=[v for k,v in row.items() if k!='Česko']
        assert tuple(map(sum,zip(*totals)))==row['Česko']
    def delta(year,month,region,field):
        return by_month[2026,10][region][field]-by_month[year,month][region][field]
    assert [delta(2026,9,'Česko',i) for i in [0,1]]==[3656,3143]
    assert delta(2025,10,'Česko',1)-delta(2025,10,'Praha',1)==-1232
    for r in read('construction-sites'):
        d=int(r['completed_sum'])-int(r['published'])
        assert d=={('2022','Středočeský'):-1,('2022','Jihočeský'):1}.get((r['year'],r['region']),0)
        if r['region']=='Česko':
            assert sum(int(r[k]) for k in ('numeric_rows','dash_rows','x_rows'))==6274
    for a,b in zip(read('project-inputs'),read('project-cash'),strict=True):
        assert list(map(str,model(a)))==list(b.values())
        # Present value of the rounded payment must match the loan to within a few crowns.
        rate=D(a['apr_pct'])/1200
        pv=sum((D(b['monthly_payment'])/(1+rate)**t for t in range(1,12*int(a['term_years'])+1)))
        assert abs(pv-D(b['loan']))<2
    pilot=read('municipal-pilot')
    assert all(D(r['amount'])==D(r['units'])*D(r['staff_hours_per_unit'])*D(r['czk_per_hour']) for r in pilot)
    assert sum(D(r['amount']) for r in pilot)==229950
    assert sum(D(r['units'])*D(r['staff_hours_per_unit']) for r in pilot)==287
    print('Tenure, Singapore denominators, Czech construction totals, loan present values and council costs passed.')
    if not raw:return
    # Invert the JSON-stat transformation using each observation’s own coordinates.
    payloads={k:json.loads(Path('.cache',k).read_text(),parse_float=D) for k in {r['source'] for r in eu}}
    for r in eu:
        source=payloads[r['source']]
        coord=dict(freq='A',unit=r['unit'],rskpovth=r['income'],age=r['age'],sex='T',
                   geo=r['country'],time=r['year'],purchase='TOTAL',tenure=r['tenure'],hhcomp=r['household'])
        index=0
        for dim,sz in zip(source['id'],source['size']):
            index=index*sz+source['dimension'][dim]['category']['index'][coord[dim]]
        assert source['value'][str(index)]==D(r['value'])
        assert source.get('status',{}).get(str(index),'')==r['flag']
    from openpyxl import load_workbook
    with open('.cache/CZTDONE','rb') as src:
        book=load_workbook(src,data_only=True,read_only=True)
        rows=[r for r in book['roky'].values if str(r[0]).isnumeric()]
        assert len(rows)==6274
        totals={k:sum(r[k] for r in rows if isinstance(r[k],int)) for k in range(27,33)}
        for r in read('construction-sites'):
            if r['region']=='Česko':
                assert totals[int(r['year'])-2020+27]==int(r['published'])
        for r in read('selected-cities'):
            record=next(w for w in rows if str(w[0])==r['code'])
            assert str(record[int(r['year'])-2020+27])==r['completed']
    pages=Path('.cache/CZBR5.txt').read_text().split(chr(12))
    assert all(v in ' '.join(pages[9].split()) for v in ['25 ze 45','69 %','73 %','42 %'])
    assert '46 rodinami' in pages[2] and '33 z 45' in pages[2]
    print('Verified all housing Eurostat coordinates, municipal workbook and Brno outcome denominators.')
