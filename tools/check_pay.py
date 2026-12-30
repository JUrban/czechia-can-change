"""Independent, rational-number replication of the payroll and benefit examples."""
from fractions import Fraction as Q
from pathlib import Path
from math import ceil
import re, subprocess

def chk_income(case,wage):
    child=case.startswith('parent')
    # Aggregate wages net of statutory charges. No health rounding at multiples of 200.
    total=(955*wage)//1000-ceil(Q(71*wage,1000))
    if case!='exempt_minimum':total-=max(0,3024-135*wage//1000)
    return total-max(0,(3*wage)//20-2570-1267*child)

def award(case,wage,nominal,cap):
    living,energy,other={'regular':(5500,2300,0),'parent14':(8050,3920,2500),'parent16':(8490,2800,2500)}[case]
    income=wage+other
    assert 5*income>8*living
    own=max(3*income,4*income-2*living)/Q(10)
    housing=max(0,min(nominal,cap)+energy-own)
    # In this domain the non-labour income is below 1.6 times the living minimum.
    bonus=max(0,(112*living-30*income-40*other)/Q(100))
    child=0 if not other else max(0,min(1000,(4*living-income)*1000/Q(living)))
    entitlement=ceil(housing+child+bonus) if housing+child else 0
    return entitlement,housing,bonus,child

def validate(read,raw=False):
    pay=read('pay-wages')
    assert len(pay)==363
    for r in pay:
        g=int(r['gross'])
        assert chk_income(r['case'],g)==int(r['net'])
        assert 669*g==Q(r['employer_base_cost'])*500
        assert Q(r['proposed_credit'])==max(0,min(600,1900-g//20))
    rents=read('pay-rents')
    assert len(rents)==154
    keys={(r['district'],r['group']):r for r in rents}
    assert len(keys)==154
    def limit(case,district):
        group='all_vulnerable' if case=='parent14' else 'standard'
        return int(keys[district,group]['two' if case.startswith('parent') else 'one'])
    grid=read('pay-households')
    assert len(grid)==909
    observed={}
    for r in grid:
        case,g,rent=r['case'],int(r['gross']),int(r['rent'])
        n=chk_income(case,g)
        cap=limit(case,'Praha')
        a,h,b,c=award(case,n,rent,cap)
        grant=max(0,min(600,1900-g//20))
        assert (a,h,b)==(int(r['benefit']),Q(r['housing']),Q(r['potential_work']))
        assert abs(c-Q(r['child']))<=Q(1,20000)
        assert Q(r['resources'])==a+n+2500*case.startswith('parent')
        assert Q(r['ungated_gain'])==ceil(h+b+c)-a
        assert Q(r['credit_counted_gain'])==grant+award(case,n+grant,rent,cap)[0]-a
        observed[case,g,rent]=int(r['resources'])
    for case,g,raise_by,rent,delta in [('regular',22400,400,4250,-209),('regular',22400,400,10000,88),
            ('regular',22400,1000,10000,220),('regular',26000,1000,10000,440),
            ('parent14',26000,1000,10000,129),('parent16',26000,1000,10000,139)]:
        assert observed[case,g+raise_by,rent]-observed[case,g,rent]==delta
    assert len(read('pay-districts'))==308
    for r in read('pay-districts'):
        c,g=r['case'],int(r['gross'])
        cap=limit(c,r['district'])
        assert cap==int(r['ceiling'])
        n,m=[chk_income(c,i) for i in [g,g+1000]]
        x,y=[award(c,v,10000,cap)[0] for v in [n,m]]
        assert (x,y,m-n+y-x)==tuple(int(r[k]) for k in ('benefit_before','benefit_after','gain'))
    for r in read('pay-timing'):
        change=int(r['higher_months'])*{400:294,1000:734}[int(r['raise_gross'])]
        v=award('regular',Q(19011)+Q(change,3),int(r['rent']),13380)[0]
        assert v==int(r['new_award'])
        assert change+3*(v-int(r['original_award']))==int(r['gain_after_three_awards'])
    bands=read('pay-distribution')
    for k,target in [('total_pct',17.268174),('male_pct',14.749245),('female_pct',20.152461)]:
        assert abs(sum(float(r[k]) for r in bands)-100)<.0001
        assert abs(sum(float(r[k]) for r in bands[:8])-target)<.000001
    areas=read('pay-areas')
    assert len(areas)==8 and abs(sum(float(r['national_share_pct']) for r in areas)-100)<.0001
    for r in areas:
        assert abs(float(r['national_low_pct'])/float(r['national_share_pct'])*100-float(r['within_area_up_to_30000_pct']))<.000051
    cost=read('pay-cost')
    assert len(cost)==96
    def subsidy(g):
        return max(0,min(g/20,600,(38000-g)/20))
    for r in cost:
        b=bands[int(r['row'])-11]
        factor=1+Q(r['pay_growth_pct'])/100
        x,y=Q(b['low'])*factor,Q(b['high'] or '150000')*factor
        mid=subsidy((x+y)/2)
        lo,hi=min(subsidy(x),subsidy(y)),(600 if x<=26000 and y>=12000 else max(subsidy(x),subsidy(y)))
        for key,t in zip(['low','midpoint','high'],[lo,mid,hi]):
            assert t==Q(r[key+'_czk'])
            assert round(3694100*12*Q(b['total_pct'])/100*t)==int(r['annual_'+key+'_czk'])
    opts=read('pay-options')
    assert len(opts)==9
    for r in opts:
        full,x,y,factor=[int(r[k]) for k in ('max_czk','taper_from','taper_end','pay_growth_pct')]
        def value(gross):
            if gross<=12000: return full*gross/12000
            if gross<=x: return full
            if gross>=y:return Q(0)
            return full*(y-gross)/(y-x)
        expected=[0,0,0]
        for band in bands:
            lo,hi=[Q(v)*(100+factor)/100 for v in (band['low'],band['high'] or '150000')]
            a,b=value(lo),value(hi)
            for i,rate in enumerate((min(a,b),value((lo+hi)/2),full if hi>=12000 and lo<=x else max(a,b))):
                expected[i]+=round(rate*443292*Q(band['total_pct']))
        assert expected==[int(r[k]) for k in ('annual_low_czk','annual_midpoint_czk','annual_high_czk')]
    dutch={int(v['annual_eur']):v for v in read('pay-dutch')}
    for g,c,d in [(24000,95259,95259),(30000,59802,45402),(32000,59802,45402),(35000,59802,45402),(46000,49532,49532)]:
        for field,target in [('net_annual',c),('with_health_annual_approx',d)]:
            assert (Q(dutch[g+1000][field])-Q(dutch[g][field]))*100==target
    for r in read('pay-singapore'):
        gross=int(r['monthly_sgd'])
        assert int(r['cpf_total'])==(gross*17+50)//100+max(0,min(gross//5,(gross-500)*3//5))
        assert int(r['cash'])+int(r['cpf_employee'])==gross
        assert int(r['cash'])+int(r['cpf_total'])==int(r['wage_and_employer_cpf'])
    assert len(read('pay-wedge'))==10
    for r in read('pay-wedge'):
        assert Q(r['cz_pct'])-Q(r['nl_pct'])==Q(r['cz_minus_nl_pp'])
    if raw:
        def pdf(k):return subprocess.check_output(['pdftotext','-layout',Path('.cache',k),'-']).decode()
        charges=[s for s in pdf('PWLH').splitlines() if 'Kč' in s]
        assert len(charges)==len(rents)
        for sentence,r in zip(charges,rents):
            vals=[int(a+b) for a,b in re.findall(r'(\d+)\s+(\d{3})\s+Kč',sentence)]
            assert vals==[int(r[k]) for k in ('one','two','three','four','five_plus')],(r,vals)
        printed=[re.findall(r'\b(\d+,\d\d)\b',s) for s in pdf('TXA11P').split('průměrné')[0].splitlines()]
        printed=[p for p in printed if len(p)==3 and p[0]!='100,00']
        assert len(printed)==len(bands)
        for row,band in zip(printed,bands):
            for value,k in zip(row,('total_pct','male_pct','female_pct')):
                assert abs(float(value.replace(',','.'))-float(band[k]))<=.005001
        assert '3 694,10' in ' '.join(pdf('TXA25P').split())
        print('Matched all 770 published district rent ceilings, 96 earnings-band shares and workforce total against separate PDFs.')
    print('Pay and support, 909 tenant scenarios, timing, 308 district cases, 96 cost rows and peer examples verified.')
