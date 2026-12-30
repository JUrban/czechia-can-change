"""Independent totals for the municipal comparison and decision sheets."""
from decimal import Decimal as D
from pathlib import Path
from statistics import median
from zipfile import ZipFile
from collections import defaultdict
from lxml import etree
import math,json,subprocess,re

def validate(read,raw=False):
    town=read('waste-municipalities')
    assert len({r['ico'] for r in town})==len(town)==6254
    assert sum(int(r['people']) for r in town)==10915839
    assert all(int(r['population_limit_czk'])==50000+2*int(r['people']) for r in town)
    assert len({r['name'] for r in town})==5459
    for r in read('waste-funding'):
        price=D(r['net_czk'])
        if r['payer']=='0':price+=D(r['net_czk'])*D(r['vat_rate'])
        assert price==D(r['eligible_czk'])
        assert int(r['request_czk'])==min(math.ceil(price/2),50000+2*int(r['people']))
    ann=read('waste-ostrava')
    assert ann[2]['fee_summary']=='156071158' and ann[2]['fee_detail']=='136071158'
    assert [int(r['income_detail'])-int(r['income_items']) for r in ann]==[0,0,20000000,0]
    assert [int(r['mixed_t'])-int(r['disposal_mixed_t']) for r in ann]==[0,5190,1623,20893]
    assert int(ann[-1]['expense_detail'])-int(ann[-1]['income_detail'])==183977474
    assert len(read('kontrola-odpadu'))==16
    for r in read('kontrola-odpadu'):
        assert int(r['prvni'])-int(r['druha'])==int(r['rozdil'])!=0
    assert sum(int(r['estimated_czk']) for r in read('waste-staff'))==93600
    assert sum(int(r['units'])*int(r['hours_each']) for r in read('waste-staff'))==120
    dep=read('waste-deposits')
    assert len(dep)==19
    vals=[D(r['scenario_czk'])/int(r['people']) for r in dep]
    assert all(round(x)==int(r['printed_czk_person']) and round(x,4)==D(r['recomputed']) for r,x in zip(dep,vals))
    assert round(sum(vals)/19,2)==D('39.33') and round(median(vals))==38
    assert round(sum(D(r['scenario_czk']) for r in dep)/sum(D(r['people']) for r in dep),2)==41
    access=read('waste-access')
    assert sum(int(x['towns']) for x in access[:3])==sum(int(x['people'])<=300 for x in town)==2185
    assert sum(int(x['residents']) for x in access[:3])==sum(int(x['people']) for x in town if int(x['people'])<=300)==378194
    assert sum(int(x['towns']) for x in access)==6254 and sum(int(x['residents']) for x in access)==10915839
    cash=read('waste-cash')
    assert len(cash)==18
    assert [int(r['gross_town_share_before_adjustments']) for r in cash if r['deposit_czk']=='4']==[300000000,225000000,195000000,150000000,75000000,30000000]
    for r in cash:
        assert D(r['annual_units'])*D(r['deposit_czk'])*(1-D(r['paid_back_pct'])/100)*D('.15')==D(r['gross_town_share_before_adjustments'])
    rates=read('waste-rates')
    assert len(rates)==36 and all(D(r['rate'])*D(r['share_pct'])/100==D(r['czk_per_t']) for r in rates)
    assert [D(r['czk_per_t'])*10 for r in rates if r['lower']=='1001' and r['material']=='plastic']==[D('61751.4'),D('67584.4')]
    food=read('waste-food')
    assert len(food)==180 and sum(bool(r['flag']) for r in food)==46
    assert sum(int(r['value']) for r in food if r['country']=='CZ' and r['unit']=='T' and r['year']=='2024' and r['sector']!='TOT')==1103901
    assert [r['value'] for r in food if r['country']=='NL' and r['flag']=='d' and r['unit']=='KG_HAB' and r['year']=='2024']==['6','5']
    eu=read('waste-eu')
    assert len(eu)==7044 and sum(bool(v['value']) for v in eu)==5833
    assert all(x['value'] or x['flag'] for x in eu)
    sg={(r['series'],r['year']):int(r['value']) for r in read('waste-sg')}
    assert len(sg)==1556 and sg['1.10','2025']==790000 and sg['2.10','2025']==140000
    for year,rate in zip(['2024','2025'],['44.03','42.85']):
        total,recycled=[sg[k,year]-sg[k+'.1',year] for k in ['1','2']]
        assert round(D(100)*recycled/total,2)==D(rate)
    sorting=read('waste-sorting')
    assert len(sorting)==1025 and not any(int(r['numeric']) for r in sorting if r['year']=='2023')
    assert [int(r['municipalities']) for r in read('waste-sensitivity')]==[206,193,205,184,134,99,180,180,170,170,74,74]
    if raw:recheck(ann,read)
    print('Waste definitions, municipal accounts, study costs, charges, food and sorting panels verified.')

def recheck(ann,read):
    root=Path('.cache')
    def data(k):return json.loads((root/k).read_bytes(),parse_float=D)
    for r in ann:
        path=root/r['account_source']
        if r['year'] in ('2022','2023'):
            with ZipFile(path) as f:
                s=''.join(etree.fromstring(f.read('word/document.xml')).xpath('//*[local-name()="t"]/text()'))
            s=re.sub(r'\s','',s)
            assert re.search(r'1345Poplatek.{1,190}?%'+r['budget_1345_k']+r'tis',s)
        else:
            s=subprocess.check_output(['pdftotext','-layout',path,'-']).decode()
            row=next(x for x in s.splitlines() if x.strip().startswith('1345 '))
            assert r['budget_1345_k'] in row.replace(' ','')
    for name in ['waste-eu','waste-food']:
        keys={}
        for r in read(name):
            k=r.get('key','MAEF')
            if k not in keys:keys[k]=data(k)
            d=keys[k]
            pos=0
            for dim in d['id']:
                i=d['dimension'][dim]['category']['index']
                label=r.get({'geo':'country','time':'year','nace_r2':'sector','wst_oper':'operation'}.get(dim,dim),next(iter(i)))
                pos=pos*len(i)+i[label]
            assert str(pos)==r['offset'] and d['status'].get(str(pos),'')==r['flag']
            assert str(d['value'].get(str(pos),''))==r['value']
    flows={}
    codes={r['Identifier']:int(r['DimensionGroupId']) for r in data('MADRA')['value']}
    for y in ('2024','2025'):
        sums=defaultdict(dict)
        for a in data('MADR'+y[2:])['value']:
            if a['Measure']=='A025448_2' and a['Value'] is not None:sums[a['RegioS']][a['Afvalsoort']]=D(a['Value'])
        flows[y]={}
        for place,obs in sums.items():
            if obs.keys()!=codes.keys():continue
            i,o,b=(sum(v for k,v in obs.items() if codes[k]==g) for g in range(1,4))
            if i>0:flows[y][place]=[i,o,b,i-o-b,obs['A053334']]
    for r in read('waste-sensitivity'):
        def choose(y):
            return {k for k,(_,_,b,d,u) in flows[y].items() if r['filter']=='all' or (abs(d)<=1 and (r['filter']=='within_1t' or (b>0 and u==0)))}
        keep=choose(r['year'])
        if int(r['matched']):keep&=choose(str(4049-int(r['year'])))
        assert len(keep)==int(r['municipalities'])
        totals=[sum(flows[r['year']][k][j] for k in keep) for j in range(5)]
        assert totals==[D(r[k]) for k in ['input_t','recovered_t','burn_t','difference_t','unknown_t']]
        for key,deduct in [('recovered_pct',0),('excluding_unknown_pct',totals[-1])]:
            assert round(100*(totals[1]-deduct)/totals[0],5)==D(r[key])
