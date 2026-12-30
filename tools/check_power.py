"""Independent checks for comparisons, plant scenarios and project file triage."""
from decimal import Decimal as D
from collections import Counter
import json, datetime, zipfile, subprocess
from pathlib import Path
import openpyxl
rawdir=Path('.cache')

def validate(read,raw):
    def get(n):return read('power-'+n)
    def total(obs,k):return sum(D(r[k]) for r in obs if r[k])
    price=get('price')
    volume=get('volume')
    assert (len(price),len(volume))==(10440,1638)
    q={(r['country'],r['component']):D(r['per_kwh']) for r in price if r['source']=='PWU2' and r['period']=='2025' and r['currency']=='EUR' and r['band']=='KWH2500-4999'}
    assert [1000*(q['CZ',k]-q['NL',k]) for k in ('NRG_SUP','NETC','TAX_FEE_LEV_CHRG')]==[D('2.7'),D('-18.8'),D('93.2')]
    assert all(not (r['country']=='CZ' and r['period']=='2026-S1' and r['band']=='MWH_GE150000') for r in price)
    for r in get('dutch'):
        assert r['eur_kwh_to2900']==r['eur_kwh_to10000']
    for row in get('usave'):
        assert sum(map(int,list(row.values())[1:9]))==int(row['fy2026_sgd'])
    sp=get('sp')
    assert len(sp)==32 and sp[-1]['quarter_start']=='2026-10-01'
    sg=get('singapore')
    hits=0
    for a in sg:
        if a['source']=='PWS2' and a['series'] in ['1','3','4','5','6']:
            t=datetime.datetime.strptime(a['period'],'%Y %b')
            record=sp[(t.year-2019)*4+(t.month-1)//3]
            assert D(list(record.values())[int(a['series'])])==D(a['reading'])
            hits+=1
        if a['source']=='PWS1':assert int(a['period'])<=2024
    assert hits==450
    peak=get('peak')
    assert total(peak[1:],'mw')==D(peak[0]['mw'])==D('11720.355')
    flow=get('flow')
    assert [a['period'] for a in flow if D(a['net_import_gwh'])>0]==['2025-06']
    for k in list(flow[0])[1:]:
        assert abs(total(flow[:-1],k)-D(flow[-1][k]))<D('.00001')
    regions=get('regions')
    assert len(regions)==15 and len(set(a['code'] for a in regions))==15
    for k in list(regions[0])[2:]:
        assert abs(total(regions[:-1],k)-D(regions[-1][k]))<D('.00001')
    pts=get('points')
    assert total(pts[1:],'points')==D(pts[0]['points'])==5480909
    assert total(pts[1:],'mwh')==D(pts[0]['mwh'])
    grid=get('queue')
    for t in ['2025_H1','2026_H1']:
        for unit in ['count','MW']:
            a={r['measure']:int(r[t]) for r in grid if r['unit']==unit}
            assert a['conditions']+a['system']+a['other']==a['refused']
            assert a['received' if unit=='count' else 'requested']-a['refused']==a['accepted' if unit=='count' else 'reported_accepted']
    assert total(get('chapter')[:-1],'czk')==D(get('chapter')[-1]['czk'])==71399184577
    charges=get('distribution')
    assert len(charges)==96
    d={(r['area'],r['year'],r['breaker_upper_a'],r['tariff']):(D(r['czk_month']),D(r['czk_mwh'])) for r in charges}
    for r in get('home-cases'):
        for code in ('D01d','D02d'):
            fixed,var=d[r['area'],r['year'],r['breaker_upper_a'],code]
            assert 1000*D(r[code.lower()+'_czk'])==12000*fixed+var*D(r['kwh'])
        assert (D(r['difference_czk'])<0)==(D(r['kwh'])<D(r['crossing_kwh']))
    for r in get('plant-cases'):
        z,=[u for u in get('vn') if (u['area'],u['voltage'])==(r['area'],r['voltage'])]
        kw,mx=int(r['reserved_kw']),int(r['peak_kw'])
        excess=max(0,mx-kw)*int(z['excess_czk_kw'])
        totals=[D(kw*int(z['reserved_'+s+'_czk_mw'])+mx*int(z['maximum_'+s+'_czk_mw']))/1000 for s in ('t1','t2')]
        assert list(map(D,list(r.values())[4:]))==totals+[excess,min(totals)+excess]
    assert [D(r['retained_czk']) for r in get('offset')]==[0,240,400,400]
    for r in get('staff'):
        assert int(r['estimated_czk'])==int(r['rate_czk'])*int(r['hours_each'])*int(r['units'])
    for r in get('budgets'):
        assert int(r['gross_cost_czk'])==int(r['households'])*int(r['per_month_czk'])*int(r['months'])
    grants=get('grants')
    assert len(grants)==len({(r['snapshot'],r['project']) for r in grants})==2978
    for r in grants:
        assert int(r['rows'])==int(r['last_row'])-int(r['first_row'])+1
        if r['eu']:assert D(r['eligible'])==D(r['eu'])+D(r['national_public'])+D(r['private'])
    now=[r for r in grants if r['snapshot']=='2026-12-01']
    assert (len(now),total(now,'rows'),len([r for r in now if r['eu']]))==(479,557,467)
    assert total(now,'eu')==D('3753124112.77') and total(now,'eu_in_claims')==D('933600264.70')
    assert Counter((bool(r['actual_end']),bool(r['eu_in_claims'])) for r in now)=={(1,1):195,(1,0):9,(0,1):9,(0,0):266}
    order=read('kontrola-uspor')
    assert len(order)==len(now)
    for r,a in zip(order,now,strict=True):
        first=next(v for v in grants if v['project']==a['project'])
        assert list(r.values())==[a['project'],a['nuts3'],first['snapshot'],first['planned_end'],a['planned_end'],a['actual_end'],a['status'],a['eu'],a['eu_in_claims']]+['']*9
    assert sum(r['prvni_plan']<='2026-10-31'<r['posledni_plan'] for r in order)==42
    assert total([r for r in now if r['planned_end']>'2026-10-31'],'eu')==D('1410500310.89')
    assert sum(r['planned_end']<='2026-10-31' and not r['actual_end'] for r in now)==205
    print('Electricity, 450 tariff checks, grants, households, plant scenarios and staff costs passed.')
    if raw: check_raw(get,grants)

def check_raw(get,grants):
    for n in range(6):
        k='PWU'+str(n)
        d=json.loads((rawdir/k).read_text())
        records=[a for a in get('price' if n<4 else 'volume') if a['source']==k]
        for a in records:
            coords=dict(geo=a['country'],time=a.get('period',a.get('year')),siec=a.get('product','E7000'),nrg_cons=a.get('band'),currency=a.get('currency'),nrg_prc=a.get('component'),tax=a.get('component'),unit='KWH' if n<4 else 'GWH',freq='S' if n<2 else 'A',nrg_bal=a.get('balance'))
            pos=0
            for dim,size in zip(d['id'],d['size']):
                pos=pos*size+d['dimension'][dim]['category']['index'][coords[dim]]
            assert D(str(d['value'][str(pos)]))==D(a.get('per_kwh',a.get('gwh')))
            assert d.get('status',{}).get(str(pos),'')==a['flag']
    for k in ['PWS0','PWS1','PWS2','PWS3']:
        source=json.loads((rawdir/k).read_text())['Data']
        entries={(r['seriesNo'],c['key']):c['value'] for r in source['row'] for c in r['columns']}
        assert all(entries[x['series'],x['period']]==x['reading'] for x in get('singapore') if x['source']==k)
    wb=openpyxl.load_workbook((rawdir/'PWYX').open('rb'),data_only=True,read_only=True)
    for i,r in enumerate(get('regions')[:-1],2):
        assert r['region'].split()[0] in wb['4.5'].cell(2,i).value
        assert r['region']==wb['4.3'].cell(3+i,1).value
        assert D(r['industry'])==round(D(str(wb['4.3'].cell(3+i,2).value))/1000,6)
    assert D(get('flow')[-1]['gross_gwh'])==round(D(str(wb['3.1']['N5'].value)),6)
    # Cross-check the separate workbook against the two published low-voltage orders.
    charges={(a['year'],a['tariff'],a['breaker_upper_a'],a['area']):a for a in get('distribution')}
    for year,first in [('2026',30),('2027',29)]:
        pages=(rawdir/('PWL'+year[2:]+'.txt')).read_text().split('\f')
        for rate,num in [('D01d',first),('D02d',first+2)]:
            page=' '.join(pages[num-1].split())
            assert 'Sazba D '+rate[1:] in page and 'ČEZ EG.D PRE jistič' in page
            for breaker in ('3x10/1x25','3x16','3x20','3x25','3x32','3x40','3x50','3x63'):
                parts=[charges.pop((year,rate,breaker,area)) for area in ('ČEZ','EG.D','PRE')]
                price=' '.join(r['czk_month'] for r in parts)
                amp=breaker.replace('/',' A a do ')
                assert f'do {amp} A včetně [Kč/měsíc] {price} ' in page,(num,year,amp,price)
                prices=' '.join(format(D(r['czk_mwh']),',.2f').replace(',',' ').replace('.',',') for r in parts)
                assert 'ČEZ EG.D PRE [Kč/MWh] '+prices in page,(num,year,prices)
    assert not charges
    pages=(rawdir/'PWH27.txt').read_text().split('\f')
    for idx,cols in [(12,[2,3]),(13,[4,5]),(15,[6]),(16,[6])]:
        offset=0
        for r in get('vn'):
            phrase=' '.join([r['voltage']]+[format(int(list(r.values())[i]),',').replace(',',' ') for i in cols])
            page=' '.join(pages[idx-1].split())
            offset=page.index(phrase,offset)+len(phrase)
    batches={s:[r for r in grants if r['snapshot']==s] for s in sorted({r['snapshot'] for r in grants})}
    from broadband import keys
    for k,stamp in keys.items():
        wb=openpyxl.load_workbook((rawdir/k).open('rb'),data_only=True,read_only=True)
        lookup={i:r for r in batches[stamp] for i in range(int(r['first_row']),int(r['last_row'])+1)}
        lo,hi=min(lookup),max(lookup)
        assert len(lookup)==hi-lo+1
        for i,row in enumerate(wb.active.iter_rows(min_row=lo,max_row=hi,values_only=True),lo):
            a=lookup.pop(i)
            assert (a['project'],a['status'],a['nuts3'])==(row[7],row[11],row[21])
            assert list(a.values())[6:10]==[v.date().isoformat() if v else '' for v in row[17:21]]
            assert list(a.values())[11:]==[str(D(str(v)).quantize(D('.01'))) if v is not None else '' for v in row[26:35]]
        assert not lookup
        wb.close()
    with zipfile.ZipFile(rawdir/'PWG26') as z:
        path,=[f for f in z.namelist() if f.endswith('obecna-cast-verze-10.pdf')]
        s=subprocess.run(['pdftotext','-','-'],input=z.read(path),stdout=subprocess.PIPE,check=True).stdout.decode()
        assert '23. 3. 2026' in s and '9.9' in s
    print('Checked 12,078 European values, Singapore records, 96 household rows, selected VN/VVN prices, region names and 7 efficiency workbooks.')
if __name__=='__main__':
    import sys
    from roads import read
    validate(read,'--raw' in sys.argv)
