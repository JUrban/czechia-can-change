"""Independent accounting and publication checks for the December 2026 fiscal vintage."""
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
import json,zipfile
from lxml import etree

def validate(read, raw=False):
    f=read('budget-filings')
    assert len({r['filing'] for r in f})==len(f)==157
    assert sum(int(r['has_description']) for r in f)==108
    assert sum(r['displayed_local_time'][:10]>='2026-11-24' for r in f)==146
    totals=defaultdict(int)
    gross=defaultdict(int)
    flow=defaultdict(int)
    amendments=read('budget-amendments')
    assert len(amendments)==26
    for r in amendments:
        a=int(r['change_czk'])
        totals[r['approved_item'],r['account']]+=a
        gross[r['account']]+=max(0,a)
        flow[r['filing'],int(r['chapter'])]+=a
    assert len(totals)==11 and all(v==0 for v in totals.values())
    assert gross=={'revenue':7512966,'expenditure':4274006691}
    assert flow['2485',313]==-1600000000 and flow['2487',313]==-1572000000
    assert flow['2486',343]==20000000 and ('2486',313) not in flow
    assert round(3172000000/gross['expenditure']*100,1)==74.2
    pension=read('pension-cash')
    assert len(pension)==166
    for r in pension:
        net=D(r['contributions_bn'])-D(r['outlays_bn'])
        gap=D(r['outlays_bn'])-D(r['admin_bn'])-D(r['benefits_bn'])
        assert abs(net-D(r['balance_bn']))<=D('0.000002')
        assert abs(gap-D(r['component_residual_bn']))<=D('0.000002')
        assert bool(D(r['component_residual_bn']))==(r['year']=='2018' and int(r['through_month'])<=7)
    assert pension[-1]['balance_bn']=='3.591033'
    cash={(r['year'],r['stage'],r['item']):D(r['czk_bn']) for r in read('state-cash')}
    for yr in ['2024','2025']:
        for stage in ['approved','revised','actual']:
            for suffix in ['','_eu_fm','_ex_eu_fm']:
                a,b,c=(cash[yr,stage,t+suffix] for t in ['receipts','outlays','balance'])
                assert abs(a-b-c)<=D('.000002')
    assert round(cash['2025','actual','balance']-cash['2025','approved','balance'],2)==D('-49.68')
    assert round(cash['2025','actual','balance_eu_fm'],2)==D('-40.77')
    imf=read('imf-fiscal')
    assert len(imf)==72
    for name,expected in [('eu-fiscal',96),('spending-functions',1760)]:
        data=read(name)
        values={(r['country'],r['year'],r['code']):D(r['pct_gdp']) for r in data}
        assert len(values)==len(data)==expected
        if name=='eu-fiscal':
            assert values['CZ','2025','D41PAY']==D('1.3')
            assert values['NL','2025','D41PAY']==D('.7')
            for r in imf:
                if r['year']=='2025' and r['source']=='IMFDEBT' and r['country']!='SGP':
                    assert values[r['country'][:2],'2025','GD']==D(r['pct_gdp'])
        else:
            assert max(r['year'] for r in data)=='2024'
            for geo in ['CZ','NL']:
                for year in range(2014,2025):
                    s=sum(values[geo,str(year),f'GF{n:02d}'] for n in range(1,11))
                    assert abs(s-values[geo,str(year),'TOTAL'])<=D('.5')
        if raw:
            # Reconstruct each flat index directly, independently of product traversal.
            source=json.loads(Path('.cache',data[0]['source']).read_bytes())
            for (geo,yr,code),value in values.items():
                categories=dict(freq='A',unit='PC_GDP',sector='S13',na_item=code,geo=geo,time=yr)
                if name=='spending-functions':categories.update(na_item='TE',cofog99=code)
                offset=0
                for dim,size in zip(source['id'],source['size']):
                    offset=offset*size+source['dimension'][dim]['category']['index'][categories[dim]]
                assert D(str(source['value'][str(offset)]))==value
    hours={r['action']:int(r['unit_count'])*int(r['hours_each']) for r in read('implementation')}
    assert sum(v for k,v in hours.items() if k.startswith('B'))==250
    assert sum(hours['B'+str(k)] for k in range(1,5))==100
    assert sum(hours[r['action']]*int(r['assumed_czk_hour']) for r in read('implementation') if r['action'].startswith('P'))==132000
    if raw:
        def pdf(key):
            return ' '.join(Path('.cache',key+'.txt').read_text().split())
        for key,amount,dest in [('CZAM1',1600000000,327),('CZAM2',20000000,343),('CZAM3',1572000000,362)]:
            with zipfile.ZipFile('.cache/'+key) as z:
                xml=etree.fromstring(z.read('word/document.xml'))
                text=' '.join(''.join(xml.itertext()).split())
                assert f'kapitole {dest}' in text
                assert ('kapitole 313' in text)==(dest!=343)
                claimed=f'{amount:,}'.replace(',',' ')
                assert claimed in text and claimed in pdf('CZ371A')
        # Headings in this source run backwards in calendar time.
        posts=pdf('CZY24D')
        assert '2024 2023 2022 2021 2020 2019' in posts
        assert 'Celkem 90 % 88 % 88 % 87 % 89,5 % 88,5 %' in posts
        assert '73 152' in pdf('CZSTA0') and '73 138 72 504' in pdf('CZSTA')
        assert 73152-14-(72739-67-168)==634
        assert '21.6%' in pdf('CZBQ3D') and '3,882.2' in pdf('CZBQ3D')
    print('Budget transfers, pensions, fiscal series and review time checked.')
