"""Independent checks for the housing paper and its discounted annual service scenarios."""
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import math, json, sqlite3, zipfile, re
from lxml import etree

def validate(read,raw=False):
    for name in ['floor','haaglanden']:
        ref="housing-examples" if name=="floor" else name
        assert Path("evidence/housing-"+name+".csv").read_bytes()==Path("research/homes/"+ref+".csv").read_bytes()
    costs=read("housing-costs")
    assert len(costs)==len(set((r['year'],r['place']) for r in costs))==240
    for year in range(2010,2026):
        group=[r for r in costs if int(r["year"])==year]
        nat,regions=group[0],group[1:]
        assert nat["place"]=="Česko" and len(regions)==14
        for key in ["buildings","dwellings","living_m2","useful_m2","investment_thousand_czk"]:
            if not all(r[key] for r in regions):
                assert (key=="useful_m2" and year==2025) or (key=="investment_thousand_czk" and year in [2010,2014,2015,2016,2017,2018])
            else:assert int(nat[key])==sum(int(r[key]) for r in regions)
    assert nat["dwellings"]=="10762" and nat["investment_thousand_czk"]=="40761605"
    for org,amount,last in [('2318',74654,'62116028.18'),('2294',45458,'38349065.26'),('2613',35798,None)]:
        rows=[r for r in read("housing-brno") if r["org"]==org]
        assert int(rows[0]["prior_actual_k"])+sum(int(r["annual_actual_k"]) for r in rows)==amount
        assert rows[-1]["year"]==rows[-1]["completed_year"]
        if not last:continue
        w=[r for r in read("housing-works") if r["org"]==org]
        assert D(w[0]["price_czk_ex_vat"])+sum(D(r["increase_czk_ex_vat"]) for r in w[1:])==D(last)
    cases=read("housing-life")
    assert len(cases)==len({tuple(r.values())[:11] for r in cases})==240
    for row in cases:
        _,rate,n,c,land,stress,d,p,b,annual,residual,*_=list(row.values())
        r=float(rate)/100
        annuity=lambda y:(1-(1+r)**-y)/r if r else y
        service=annuity(30)-annuity(int(d))
        occupied=service*int(n)*float(p)/100-int(b)*annuity(30)
        value=1e6*(float(c)*(1+int(stress)/100)+int(land)-int(residual)/(1+r)**30)+int(annual)*int(n)*service
        assert abs(float(row['pv_czk'])-value)<.006
        assert abs(float(row['pv_extra_occupied_years'])-occupied)<1e-6
        assert row['czk_per_extra_occupied_year']==(str(round(value/occupied)) if occupied>0 else '')
    for label in ('town','year'):
        rows=read('housing-hdb-'+label)
        total=Counter()
        for row in rows:
            x={k:int(v) for k,v in list(row.items())[1:]}
            assert x['rental']+x['sold']==x['units']
            total.update(x)
        assert [total[k] for k in ('records','residential_blocks','units','rental','rental_in_mixed')]==[13392,10817,1179156,65249,8115]
    assert rows[-1]['year_completed']=='2026' and rows[-1]['records']=='127'
    assert sum(int(r['units']) for r in rows[:-1])==1167327
    if raw:originals(read,costs)
    print("Housing checks passed for Czech costs and works, HDB, Haaglanden, area tests and 240 scenarios.")

def originals(read,costs):
    # Parse the numerical cells directly from spreadsheet XML and compare row by row.
    ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    for key in ('HREG','CZHBASIC'):
        with zipfile.ZipFile('.cache/'+key) as z:
            wb=etree.fromstring(z.read('xl/workbook.xml'))
            for n,s in enumerate(wb.find(ns+'sheets'),1):
                subset=[r for r in costs if r['source']==key and r['sheet']==s.get('name')]
                if not subset:continue
                sheet=etree.fromstring(z.read('xl/worksheets/sheet%d.xml'%n))
                data={cell.get('r'):cell.findtext(ns+'v') for cell in sheet.iter(ns+'c') if cell.get('t')!='s'}
                for r in subset:
                    for col,label in zip('CDFGH' if key=='HREG' else 'CDNOP',('buildings','dwellings','living_m2','useful_m2','investment_thousand_czk')):
                        cell=col+r['row']
                        if r[label]:assert D(data[cell])==D(r[label])
                        else:assert not data.get(cell)
    with sqlite3.connect(':memory:') as db:
        db.execute('create table blocks(y,t,r,s,u)')
        for k in "HSGR0 HSGR1 HSGR2 HSGR3 HSGROW2".split():
            for x in json.loads(Path('.cache',k).read_text())['result']['records']:
                r=sum(int(x[f+'_rental']) for f in ('1room','2room','3room','other_room'))
                u=int(x['total_dwelling_units'])
                db.execute("insert into blocks values(?,?,?,?,?)",(x['year_completed'],x['bldg_contract_town'],r,u-r,u))
        for dim,label in [('y','year'),('t','town')]:
            data=db.execute('select '+dim+',count(*),sum(u>0),sum(u),sum(s),sum(r),sum(s>0 and r>0),sum(r*(s>0)),sum(r>0 and s=0) from blocks group by 1 order by 1')
            assert [list(map(str,x)) for x in data]==[list(r.values()) for r in read('housing-hdb-'+label)]
    for key in ('HVD3B','HHD1B'):
        import hashlib
        assert hashlib.sha256(Path('.cache',key).read_bytes()).hexdigest()==json.loads(Path('.cache',key+'.meta').read_text())['url'].split('hash=')[-1]
    assert Path('.cache/CZPROCED.txt').read_bytes()==Path('.cache/HADM.txt').read_bytes()
