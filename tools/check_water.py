"""Audit comparisons, links, household calculators and source transcriptions."""
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP
from subprocess import check_output
import re
def verify_sources(read):
    from power import sheet
    excluded={(r['source'],int(r['excel_row'])) for r in read('water-exclusions')}
    data={(r['source'],int(r['row'])):r for r in read('water-returns')}
    sites={}
    for key in ['WAVP','WAKP','WAV','WAK']:
        book=sheet(key)
        rows=book.worksheets[0].iter_rows(min_row=4,values_only=True)
        labels=[str(x).strip() for x in next(rows)]
        s=key[2]
        for j,row in enumerate(rows,5):
            if str(row[12]).strip():
                excluded.remove((key,j))
                continue
            r=data.pop((key,j))
            refs=row[11].split(';')
            sites.setdefault(key,{})[j]=(len(refs),frozenset(refs))
            assert str(row[0])==r['comparison']
            v=dict(zip(labels,row))
            theory,=[v[s+'E'+str(t).zfill(2)] for t in (9,10,11) if isinstance(v[s+'E'+str(t).zfill(2)],(float,int))]
            for col,val in [('theoretical',theory),('limit',v['SÚC']),('short_k',v[s+'OM10']),('minimum_k',v[s+'OM07']),('assets_k',v[s+'OM00']),('price',v['ZVC30' if s=='V' else 'ZKC34'])]:
                assert abs(float(r[col])-val)<1e-6,(key,j,col,val,r[col])
            assert row[labels.index('SÚC')+2]==r['printed_over']
        book.close()
    assert not excluded and not data
    for k in ['WAV','WAK']:
        before,after=sites[k+'P'],sites[k]
        freqs=[Counter(a for _,keys in group.values() for a in keys) for group in (before,after)]
        both=[Counter(group.values()) for group in (before,after)]
        pairs=set()
        rev={entry:j for j,entry in before.items()}
        for j,entry in after.items():
            n,keys=entry
            if len(keys)==n and all(ct[entry]==1 for ct in both):
                pairs.add((rev[entry],j,n,int(all(ct[a]==1 for ct in freqs for a in keys))))
        assert pairs=={tuple(int(r[c]) for c in ('row_before','row_after','n_records','no_overlap')) for r in read('water-pairs') if r['source_after']==k}
    def pdf(key):
        return check_output(['pdftotext','-layout','.cache/'+key,'-']).decode().split('\f')
    def dense(t):
        return re.sub(r'\s','',t).replace(',','.')
    for r in read('water-quality'):
        pages=pdf(r['source'])
        t=dense(pages[14]+pages[15])
        assert ''.join(r[x] for x in ('zones','samples','results')) in t
        for field in ('nmh_tests','nmh_over','mh_tests','mh_over'):assert r[field] in t,(r,field)
    for r in read('water-brno'):
        t=dense(''.join(pdf(r['source'])))
        for v in list(r.values())[3:]:assert v in t,(v,r)
    for r in read('water-rates'):
        k=r['sources'].split('+')[0]
        if k.startswith('URK'):
            assert r['first']+r['sewer'] in dense(pdf(k)[0])
    print('Water raw sources, exclusions and independent link check OK')

def validate(read,raw):
    from water_stats import build
    for file,(cols,vals) in build(read).items():
        for r,v in zip(read(file),vals,strict=True):
            assert list(r.values())==list(map(str,v)),(file,list(r.values()),v)
    data=read('water-returns')
    assert len(data)==10392 and len(read('water-exclusions'))==662
    assert len(read('water-pairs'))==4418
    for r in data:
        a,b=(80,45) if r['service']=='water' else (90,40)
        need=D(r['network_k'])/a+D(r['plant_k'])/b
        assert abs(need-D(r['minimum_k']))<D('.00001')
        assert abs(max(need-D(r['model_k']),0)-D(r['short_k']))<D('.00001')
    diff=[r for r in data if abs(D(r['theoretical'])-D(r['limit'])-D(r['printed_diff']))>D('.000001')]
    assert len(diff)==360 and all(r['source']=='WAV' for r in diff)
    assert sum(D(r['printed_diff'])==0 for r in diff)==11
    assert sum(abs(D(r['printed_diff'])+D(r['limit']))<D('.000001') for r in diff)==349
    for r,a in zip(diff,read('kontrola-cen'),strict=True):
        assert a['radek']==r['row'] and a['prekroceni_podle_ceny']==('ANO' if D(r['theoretical'])>D(r['limit']) else 'NE')
    assert len(read('kontrola-obnovy'))==18
    totals=[(int(r['price_over']),int(r['scenario_over']),int(r['printed_over'])) for r in read('water-summary') if r['group']=='all']
    assert totals==[(79,689,689),(61,579,511),(280,1487,1487),(171,1221,1221)]
    def cents(v):return D(v).quantize(D('.01'),rounding=ROUND_HALF_UP)
    for r in read('water-brno'):
        assert cents((D(r['own_cost_m'])+D(r['profit_m']))/D(r['volume_m_m3']))==D(r['net'])
        assert cents(D(r['net'])*D('1.12'))==D(r['gross'])
    for r in read('water-quality'):
        for c in ('nmh','mh'):
            assert cents(D(10000)*D(r[c+'_over'])/D(r[c+'_tests']))==D(r[c+'_per_10000'])
    for r in read('water-bills'):
        a=D(r['annual_m3'])
        t=r['tariff_year']=='2027'
        if r['currency']=='SGD':
            over=max(D(0),D(r['peak_m3'])-40)
            value=((D('1.43')+D('.72')+D('1.09'))*(a-over)+(D('1.81')+D('1.18')+D('1.40'))*over)*D('1.09')
        elif r['currency']=='EUR':
            l=1 if r['residents']=='1' else 3
            value=(D('89.10')+a*D('1.987'))*D('1.09')+D('200.15')+l*D('96.54') if t else (D('90.55')+a*D('1.617'))*D('1.09')+D('186.85')+l*D('92.79')
        else:
            value=a*D({'Brno':['110.18','121.68'],'Praha':['157.21','163.81'],'Rychnov nad Kněžnou':['91.02','94.84']}[r['city']][int(t)])
        assert cents(value)==D(r['total'])==D(r['board'])+D(r['utility'])
    assert sum(int(r['estimated_czk']) for r in read('water-staff'))==153600
    if raw:verify_sources(read)
    print('Water, wastewater, quality, annual bill and pricing checks OK')
