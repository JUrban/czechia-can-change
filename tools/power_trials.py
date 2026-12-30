"""Illustrations for a specified contract, a benefit component and administrative review."""
from decimal import Decimal as D
from roads import read
from power import save

def home(fixed,rate,kwh):
    return 12*D(fixed)+D(rate)*D(kwh)/1000

def industrial(row,kw,maximum):
    r,p=D(kw)/1000,D(maximum)/1000
    cases=[D(row['reserved_'+key+'_czk_mw'])*r+D(row['maximum_'+key+'_czk_mw'])*p for key in ['t1','t2']]
    surcharge=max(maximum-kw,0)*D(row['excess_czk_kw'])
    return [*cases,surcharge,min(cases)+surcharge]

def incidence(route,old,new,allowance=2300):
    # Eligible single tenant, positive component, bills are qualifying period averages.
    cap=D('1.2')*allowance
    def recognised(v):return min(v,cap) if route=='actual' else allowance
    offset=recognised(old)-recognised(new)
    return [old,new,old-new,recognised(old),recognised(new),offset,old-new-offset]

def model():
    inputs=read('power-distribution')
    out=[]
    for a in inputs:
        if a['tariff']!='D01d':continue
        yr,zone,breaker=(a[k] for k in ('year','area','breaker_upper_a'))
        b,=[x for x in inputs if (x['year'],x['area'],x['tariff'],x['breaker_upper_a'])==(yr,zone,'D02d',breaker)]
        cross=12000*(D(b['czk_month'])-D(a['czk_month']))/(D(a['czk_mwh'])-D(b['czk_mwh']))
        for kwh in [1000,2000,3000,3500,5000]:
            p,q=[home(row['czk_month'],row['czk_mwh'],kwh) for row in [a,b]]
            out.append([yr,zone,breaker,kwh,p,q,p-q,round(cross,3)])
    save('power-home-cases','year area breaker_upper_a kwh d01d_czk d02d_czk difference_czk crossing_kwh',out)
    out=[]
    for row in read('power-vn'):
        for kw,peak in [(2000,1300),(2000,1100),(2000,1700),(1500,1300),(1500,1700)]:
            out.append([row['area'],row['voltage'],kw,peak,*industrial(row,kw,peak)])
    save('power-plant-cases','area voltage reserved_kw peak_kw t1_czk t2_czk excess_czk combined_czk',out)
    save('power-offset','route before_czk after_czk fall_czk before_recognised after_recognised housing_fall retained_czk',[
        [route,*incidence(route,old,old-400)] for route,old in [('actual',2500),('actual',3000),('actual',3400),('flat',2500)]])
    save('power-budgets','coverage per_month_czk households months gross_cost_czk',[
        [key,monthly,n,months,monthly*n*months] for key,monthly,n,months in [('smaller',250,50000,6),('larger',250,200000,6),('full_year',250,200000,12)]])
if __name__=='__main__':model()
