"""Independent aggregate, probability and scale checks for decision guide."""
import math
from decimal import Decimal as D
from pathlib import Path

def validate(read,raw):
    cls=read('reach-classes')
    for key,n in [('OFC31',15),('OFC32',7)]:
        block=[r for r in cls if r['key']==key]
        assert len(block)==n
        for k,v in zip(['grade6','special','other'],[5320,392,4928]):
            assert int(block[0][k])==sum(int(r[k]) for r in block[1:])==v
        for r in block:
            assert int(r['special'])+int(r['other'])==int(r['grade6'])
        if raw:
            from lxml import html
            page=html.fromstring(Path('.cache/'+key).read_text('cp1250'))
            assert '2025/2026' in page.xpath('string(//title)')
            rows=page.xpath('//table')[1].xpath('.//tr')
            assert '6.'==rows[2].xpath('./td|./th')[-5].text_content().strip()
            for r in block:
                i=int(r['row'])-1
                assert r['label'] in rows[i].text_content()
                for j,k in [(i,'grade6'),(i+1,'special')]:
                    assert r[k]==rows[j].xpath('./td|./th')[-5].text_content().strip()
    q=read('reach-prague')
    orig={r['id_sof']:r for r in read('school-choices') if (r['round'],r['area'],r['route'],r['founder'],r['sample'])==('1','CZ010','GY4','veřejné/státní','1')}
    assert len(orig)==len(q)==len(set(r['id_sof'] for r in q))==58
    for r in q:
        assert all(r[k]==orig[r['id_sof']][k] for k in ('places','first','admitted'))
        x=int(r['places'])-int(r['admitted'])
        assert x==int(r['net'])==int(r['below'])-int(r['above'])
        assert min(int(r['below']),int(r['above']))==0
        assert int(r['first_below'])==(int(r['places'])>int(r['first']))
    assert [sum(int(r[k]) for r in q) for k in ['places','first','admitted','below','above']]==[2394,3400,2315,80,1]
    t=[r for r in q if int(r['below'])>0]
    assert len(t)==20 and sum(int(r['first_below']) for r in t)==8
    assert sum(int(r['first_below'])*int(r['below']) for r in t)==64
    maths=read('reach-maths')
    assert len(maths)==18
    for r in maths:
        n=int(r['classes'])
        fte=n*(100+int(r['reserve_pct']))/1100
        assert abs(float(r['fte'])-fte)<.000501
        assert int(r['payroll_czk'])==round(12*55280*1.338*fte)
        assert int(r['combined_czk'])-int(r['payroll_czk'])==int(r['local_czk'])==n*20000
    assert len(read('reach-repair'))==12
    for r in read('reach-repair'):
        assert int(r['units'])*int(r['czk_per_unit'])==int(r['works_czk'])==4*int(r['annual_4y_czk'])
        assert int(r['annual_operation_renewal_czk'])==int(r['units'])*45000
    assert len(read('reach-screen'))==28
    for r in read('reach-screen'):
        n=D(r['offers'])
        assert n in (2400,61695)
        gain=D(r['points'])/100
        assert D(r['extra'])==gain*n
        assert D(r['help_czk'])==n*D(r['hourly'])/2
        assert D(r['procedures_czk'])==gain*n*D(r['exam'])
        assert D(r['total_czk'])==n*(D(r['hourly'])/2+gain*D(r['exam']))
        if gain:assert abs(D(r['per_extra_czk'])-(D(r['hourly'])/2/gain+D(r['exam'])))<=D('.5')
        else:assert not r['per_extra_czk']
    # Independently integrate two binomials using log-factorials and the control CDF.
    n=2400
    log=[math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1) for i in range(n+1)]
    def pmf(p):
        return [math.exp(v+i*math.log(p)+(n-i)*math.log1p(-p)) for i,v in enumerate(log)]
    assert len(read('reach-rule'))==42
    for r in read('reach-rule'):
        p=int(r['usual_pct'])/100
        assert int(r['arm'])==n
        k=int(r['minimum_extra'])
        prob=pmf(p+int(r['true_points'])/100)
        t=s=0
        for i,v in enumerate(pmf(p)[:n+1-k]):
            s+=v
            t+=prob[i+k]*s
        assert abs(t-float(r['hit_probability']))<5.1e-9
    print('Checked national scales, class margins, Prague residuals and 42 probability calculations.')
