"""Independent arithmetic and source checks for the ten-page argument."""
from math import log
from pathlib import Path
import csv
def validate(read,raw):
    countries={'CZE','DNK','EST','NLD','SGP','SVK','SVN'}
    target={(k,y) for k in countries for y in range(1995,2024)}
    inputs=read('gap-inputs')
    a={(r['countrycode'],int(r['year'])):r for r in inputs}
    assert set(a)==target and len(inputs)==203
    if raw:
        from openpyxl import load_workbook
        wb=load_workbook(open('.cache/CAPWT','rb'),read_only=True,data_only=True)
        rows=wb['Data'].values
        fields=next(rows)
        for t in rows:
            if (t[0],t[3]) in target:
                r=a[t[0],t[3]]
                assert [float(x) for x in list(r.values())[2:]]==[t[i] for i in [6,7,8,13,12,5,18]]
                if t[0] in ('NLD','CZE','SGP') and t[3] in (1995,2023):
                    d=dict(zip(fields,t))
                    assert d['i_outlier']=='Regular'
                    assert d['i_xm']==('Benchmark' if t[3]==1995 else 'Extrapolated')
                    assert d['i_cig']==('Benchmark' if t[0]=='NLD' and t[3]==1995 else 'Extrapolated')
                    if (t[0],t[3])==('SGP',1995):
                        assert (round(d['csh_x'],3),round(d['csh_m'],3))==(2.757,-3.303)
                target.remove((t[0],t[3]))
        assert not target
    def close(actual,pred,tol=.00051):
        assert abs(float(actual)-pred)<tol,(actual,pred)
    assert len(read('gap-levels'))==203
    for r in read('gap-levels'):
        t=a[r['country'],int(r['year'])]
        pop,work,h,out,exp,_,vol=map(float,list(t.values())[2:])
        for val,pred in zip(list(r.values())[2:],[out/pop,100*work/pop,h,out/work/h,exp/pop,vol/work/h],strict=True):
            close(val,pred)
    ratios=read('gap-ratios')
    assert len(set((r['peer'],r['measure'],r['year']) for r in ratios))==len(ratios)==522
    for r in ratios:
        year=int(r['year'])
        x=a['CZE',year]
        y=a[r['peer'],year]
        def rel(field):return float(x[field])/float(y[field])
        work=rel('emp')
        pop=rel('pop')
        hours=rel('avh')
        m=rel(r['measure'])
        for val,ln,pred in zip(list(r.values())[3:7],list(r.values())[7:],[m/pop,m/work/hours,hours,work/pop],strict=True):
            close(val,100*pred,.000051)
            close(ln,100*log(pred),.000051)
        close(r['log_head'],sum(map(float,list(r.values())[-3:])))
    assert len(read('gap-changes'))==42
    for r in read('gap-changes'):
        x,y=[a[r['country'],int(r[k])] for k in ('first','last')]
        for cost,div in zip(list(r.values())[3:],[['pop'],['emp'],['emp','avh']],strict=True):
            def rate(t):
                n=float(t['rgdpna'])
                for d in div:n/=float(t[d])
                return n
            close(cost,100*(rate(y)/rate(x)-1))
    hist=read('gap-history')
    assert {(r['peer'],int(r['base_year'])) for r in hist}=={(k,t) for k in countries-{'CZE'} for t in (1995,2008,2019)} and len(hist)==18
    def hourly(k,t,field):
        row=a[k,t]
        return float(row[field])/float(row['emp'])/float(row['avh'])
    for row in hist:
        k=row['peer']
        t=int(row['base_year'])
        scale=hourly('CZE',2023,'cgdpo')/hourly(k,2023,'cgdpo')
        def change(c):return hourly(c,2023,'rgdpna')/hourly(c,t,'rgdpna')
        for actual,pred in zip(list(row.values())[2:],[scale,change('CZE')/change(k),scale*change(k)/change('CZE'),hourly('CZE',t,'cgdpo')/hourly(k,t,'cgdpo')],strict=True):
            close(actual,100*pred,.000051)
    options=read('gap-decisions')
    for r in options:
        assert int(r['units'])*int(r['unit_czk'])==int(r['czk'])
    review,=[r for r in options if r['action']=='firms']
    assert review['year']=='once' and int(review['czk'])==(24*3+24+16)*600
    assert sum(int(r['czk']) for r in options if r['year']=='once')==216000
    maximum=250000  # Retain the former, withdrawn option for comparison only.
    for cost,current_topup,new_topup in [(300000,75000,150000),(600000,150000,350000)]:
        assert cost-cost*3//4==current_topup and cost-min(cost//2,maximum)==new_topup
    assert len(options)==7 and sum(int(r['czk']) for r in options if r['year']=='annual')==sum([24084000, 30000000, 7500000, 44728875])
    print('Checked 203 PWT rows, 522 decompositions, 42 changes, 18 historical comparisons and seven cost lines.')
