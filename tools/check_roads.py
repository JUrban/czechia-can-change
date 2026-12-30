"""Independent checks for safety counts, population exposures, contract scope and cost illustrations."""
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
import json,re

def validate(read,raw):
    area=read('road-regions')
    assert len({(r['region'],r['year']) for r in area})==len(area)==90
    observed=read('road-locations')
    assert len(observed)==18
    residuals={}
    for r in observed:
        match=[z for z in area if z['year']==r['year']]
        national=next(z for z in match if z['region']=='Celkem ČR')
        n=int(r['total'])
        assert n==int(national[r['measure']])==sum(int(z[r['measure']]) for z in match if z!=national)
        gap=n-sum(int(r[k]) for k in ['motorway','built_up_other','outside_other'])
        assert gap==int(r['residual'])
        if gap:residuals[r['year'],r['measure']]=gap
    assert residuals=={('2021','injury_crashes'):-21,('2021','killed_30d'):1,('2022','killed_30d'):11,
                       ('2023','killed_30d'):3,('2025','killed_30d'):-1}
    changes=read('road-review')
    assert len(changes)==15
    for r in changes:
        z=sorted([row for row in area if row['region']==r['region']],key=lambda row:row['year'])
        assert len(z)==6
        for measure,c in [('killed_30d','deaths'),('injury_crashes','crashes')]:
            a,b=[sum(int(row[measure]) for row in group) for group in (z[:3],z[3:])]
            assert [a,b,b-a]==[int(r[key]) for key in [c+'_2020_22',c+'_2023_25','delta_'+c]]
        assert int(r['delta_crashes'])>0
    assert sum(int(r['delta_deaths'])<0 for r in changes if r['region']!='Celkem ČR')==9
    sg=read('road-singapore')
    pop={(r['country'],r['year']):D(r['value']) for r in read('wdi') if r['series']=='SP.POP.TOTL'}
    reported={(r['country'],r['year']):r for r in read('road-reported') if r['country']=='SGP'}
    for (country,y),r in reported.items():
        total=sum(int(s['people']) for s in sg if s['year']==y and s['measure']=='killed' and s['included_in_parent']=='0' and not s['category'].startswith('Total'))
        assert total==int(r['deaths'])
        assert abs(D(1000000)*total/pop[country,y]-D(r['published_per_million']))<=D('0.05')
    points={(r['country'],r['year'],r['series']):r for r in read('road-burden')}
    assert len(points)==37
    for (c,y,key),r in points.items():
        n=D(r['deaths'])
        assert D(r['population'])==pop[c,y]
        assert round(n*10**6/pop[c,y],4)==D(r['per_million'])
        if c=='SGP':assert r['per_bn_road_table']==r['per_bn_territory']==''
        if c!='SGP' and y=='2024':
            assert r['territory_m_vkm']==r['road_table_m_vkm']
            assert round(1000*n/D(r['territory_m_vkm']),4)==D(r['per_bn_road_table'])==D(r['per_bn_territory'])
    assert [int(points['NLD','2025',s]['deaths']) for s in ('national','CARE')]==[759,612]
    assert [int(points['CZE','2025',s]['deaths']) for s in ('yearbook','CARE','CDV24h','CDV30d')]==[477,477,421,475]
    for r in read('road-netherlands'):
        assert sum(int(r[k]) for k in ('cyclists','passenger_car','other'))==int(r['total'])==int(points['NLD',r['year'],'national']['deaths'])
    files=read('road-orders')
    parts=read('road-sections')
    sheet=read('kontrola-useku')
    costs=read('road-districts')
    assert len({r['version'] for r in files})==10
    assert len(parts)==len({r['key'] for r in parts})==len(sheet)==88
    assert len(costs)==6
    assert sum(D(r['net_czk']) for r in costs)==D('974130')
    assert sum(D(r['gross_czk']) for r in costs)==D('1178697.30')
    assert sum(D(r['km']) for r in costs)==D('159.723')
    assert sum(D(r['net_czk']) for r in files if r['buyer_type']=='ŘSD')==2624159
    for area in costs:
        rows=[r for r in parts if r['district']==area['district']]
        assert len(rows)==int(area['sections'])
        assert sum(D(r['to_km'])-D(r['from_km']) for r in rows)==D(area['km'])
        assert D(area['gross_czk'])==D('1.21')*D(area['net_czk'])
    for a,b in zip(parts,sheet,strict=True):
        assert D(a['to_km'])-D(a['from_km'])==D(a['length_km'])>0
        assert list(a.values())==list(b.values())[:8]
        assert not any(list(b.values())[8:])
    totals=Counter()
    for r in read('road-staff'):
        assert int(r['estimated_czk'])==int(r['units'])*int(r['hours_each'])*int(r['rate_czk'])
        totals[r['stage']]+=int(r['estimated_czk'])
    assert totals=={'1':124000,'2':108000}
    for r in read('road-option'):
        n=int(r['years'])
        i=D(r['real_pct'])/100
        factor=(1-(1+i)**(-n))/i if i else n
        assert round(D(r['capital_czk'])+D(r['upkeep_czk_per_year'])*factor,2)==D(r['pv_czk'])
        assert round(D(r['capital_czk'])/factor+D(r['upkeep_czk_per_year']),2)==D(r['annual_equivalent_czk'])
    from portfolio import combine
    portfolio=read('portfolio')
    for r,line in zip(portfolio,combine(read),strict=True):assert list(r.values())==list(map(str,line))
    assert sum(D(r['units']) for r in portfolio if r['unit']=='hour')==4895
    assert sum(D(r['amount_czk']) for r in portfolio)==8049270
    assert sum(D(r['price_stress_czk']) for r in portfolio)==D('10061587.50')
    print('Crash totals, source alternatives, 88 section lengths, staff hours and cost sensitivities checked.')
    if not raw:return
    cache=Path('.cache')
    # Compute each flattened coordinate directly in the Eurostat dimension order.
    sets={}
    for r in read('road-eu'):
        k=r['source']
        if k not in sets:sets[k]=json.loads((cache/k).read_text())
        obj=sets[k]
        coord={'geo':r['geo'],'time':r['year'],'age':r['age'],'freq':'A','sex':'T','unit':r['unit'],'mot_nrg':'TOTAL',
               'vehicle':r['category'] if k=='EUMODES' else 'TOTAL','regisveh':r['category'],
               'tra_infr':r['category'],'pers_cat':r['category']}
        idx=0
        for d,size in zip(obj['id'],obj['size']):
            idx=idx*size+obj['dimension'][d]['category']['index'][coord[d]]
        assert str(idx)==r['index'] and D(str(obj['value'][str(idx)]))==D(r['value'])
        assert obj.get('status',{}).get(str(idx),'')==r['status']
    text=lambda name:(cache/(name+'.txt')).read_text()
    # The PDF version provides an independently extracted second copy of the regional HTML series.
    region_text=text('CZYB25').split('\f')[156]
    for section,col in [('6.5.1.','injury_crashes'),('6.5.2.','people_injured'),('6.5.3.','killed_30d')]:
        lines=region_text.split(section)[1].split('2025',1)[1].split('Zdroj')[0].splitlines()
        values=[re.split(r'\s{2,}',z.strip()) for z in lines if re.search(r'\s+\d+\s{2,}\d+',z)]
        assert len(values)==15
        for name,line in zip(dict.fromkeys(r['region'] for r in read('road-regions')),values):
            expect=[r[col] for r in read('road-regions') if r['region']==name]
            assert [re.match(r'[\d ]+',s)[0].replace(' ','') for s in line[1:7]]==expect,(name,line)
    for r in files:
        assert r['official_attachment'] in (cache/(r['metadata']+'.links')).read_text()
        assert 'Uzavřena '+r['signed'] in text(r['metadata'])
        assert 'ID Verze: '+r['version'] in text(r['metadata'])
        price=''.join(text(r['source']).split()).replace('.','')
        if r['source']=='RPILSP1':
            assert '284350,00' in price and '21%' in price
            assert D('284350')/D('1.21')==D(r['net_czk'])
        else:
            assert str(int(D(r['net_czk']))) in price,(r['source'],r['net_czk'])
    assert 'první posouzení' in text('CZROAD178').lower() and 'v roce 2024' in text('CZROAD178')
    assert 'Čl.II zákona č. 178/2021' in text('CZROADACT')
    assert '178/2022 Sb.' in text('CZOP178')
    print('Eurostat source coordinates, Czech yearbook PDF, contract amounts and transitional act checked.')
