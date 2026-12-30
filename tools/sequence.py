"""Rebuild the four-year calendar and funding comparisons, in the repository root."""
import csv, sys, itertools
from decimal import Decimal as D
from pathlib import Path
src=Path('research/sequence')
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('evidence')
def save(stem,fields,rows):
    with (out/('seq-'+stem+'.csv')).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([fields.split(),*rows])
def rows(name):
    with (src/(name+'.csv')).open() as f:return list(csv.DictReader(f))

# Never extend a projection beyond its printed horizon. Amounts in CZK billion.
series={
 'SEPLAN1': (2025,'plan',[-21,-26,-28,-20,-16,-12],[443,456,469,466,468,466]),
 'CZ30': (2025,'outlook',[-22,-28,-35,-30,-29],[442,458,474,491,497]),
 'SEEC2': (2026,'forecast',[-27,-33,-33],[459,475,495])
}
gdp=dict(enumerate([8573,8957,9527,10029,10541],2025))
macro=[]
for source,(start,kind,bal,debt) in series.items():
    for i,(b,d) in enumerate(zip(bal,debt,strict=True)):
        y=start+i
        bp=10*(b-series['SEPLAN1'][2][y-2025])
        macro.append([source,kind,y,D(b)/10,D(d)/10,gdp.get(y,''),bp,
                      D(bp)*gdp[y]/10000 if y in gdp else ''])
save('macro','source publication year balance_pct_gdp debt_pct_gdp nov_mf_gdp_bn balance_minus_june_bp illustrative_difference_bn',macro)
save('path','source year annual_pct since_2025_pct',
     [['DEE26',2027+i,D(a)/10,D(c)/10] for i,(a,c) in enumerate([(54,121),(27,152),(24,179),(22,205)])])

# SEMU6 table 11. Additions include transfers from profit, not an extra flow.
funds=[
 ('1','total',3531579,2090381,1779983,3841976),
 ('2','reserve',253001,16065,13405,255660),
 ('3','capital',598632,596858,552742,642748),
 ('4','scholarship',58857,66327,43867,81317),
 ('5','remuneration',93538,9657,5720,97475),
 ('6','designated',753561,632426,492359,893628),
 ('6a','of_which_research',37593,75153,37593,75153),
 ('6b','of_which_other_public',27650,43572,25773,45449),
 ('7','social',33518,40818,33204,41132),
 ('8','operating',1740472,728230,638686,1830016)]
save('funds','row fund opening_thousand additions_thousand use_thousand closing_thousand closing_minus_calculated_thousand',
 [[i,k,a,b,c,d,d-a-b+c] for i,k,a,b,c,d in funds])
for j in range(2,6):
    assert abs(sum(r[j] for r in funds if r[0] in '2345678')-funds[0][j])<=2

# Two outcomes are distinct, a service provided and payment for it. Nothing is paid late by design.
allmonths=rows('monthly')
def schedule(t,renew,lag,gain,price,months):
    cases=4*gain
    plan=[r for r in allmonths if (int(r['teams']),int(r['renewal']))==(t,renew)]
    assert len(plan)==48
    for m,r in enumerate(plan,1):
        a,b,d,f=[int(r[k]) for k in ('procurement','navigation','discharge','childcare')]
        c=price*cases if 8<=m<=13 else 0
        paid=price*cases if 8+lag<=m<=13+lag else 0
        e=240000 if 7<=m<7+months else 0
        if gain==5 and price==8000 and months==6:
            assert c==int(r['procedures']) and e==int(r['research'])
        yield [a,b,c,d,e,f,a+b+c+d+e+f,paid,a+b+paid+d+e+f]

def byperiod(step,params):
    m=list(schedule(*params))
    due=0
    for j in range(0,48,step):
        amounts=list(map(sum,zip(*m[j:j+step])))
        due+=amounts[2]-amounts[7]
        assert due>=0
        yield [2027+j//12,1+j%12//3,*amounts,due]
    assert due==0
labels='procurement navigation procedures discharge research childcare service_czk procedures_paid_czk cash_proxy_czk unpaid_procedures_czk'
q=[]
for p in itertools.product((1,3),(0,1),(0,1,2)):
    q.extend([*p,*r] for r in byperiod(3,(*p,5,8000,6)))
save('quarter','teams renew lag_months year quarter '+labels,q)
annual=[]
for p in itertools.product((1,3),(0,1),(0,1,2),(0,2,5,8),(4000,8000,12000),(0,3,6,9)):
    annual.extend([*p,r[0],*r[2:]] for r in byperiod(12,p))
save('years','teams renew lag_months gain_pp price_czk bridge_months year '+labels,annual)
print('Quarterly rows and annual scenarios:',len(q),len(annual))
# A worked school alternative. Split by 4 and 6 teaching months. No teacher cover deducted.
teaching=D(1936529)
example=[[2027,teaching*4/10,400000,0],[2028,teaching*6/10,0,240000]]
total=sum(sum(v[1:]) for v in example)
assert total==D(next(r for r in rows('overlap') if r['item']=='maths')['additional_czk'])
save('school','year teaching_czk local_czk evaluation_czk total_czk',[v+[sum(v[1:])] for v in example])
# Narrower staff option. The tests do not create staff authority across institutions.
with open('evidence/implementation.csv') as f:tasks=list(csv.DictReader(f))
priority=[]
for r in tasks[:4]:
    h=int(r['unit_count'])*int(r['hours_each'])
    priority.append([r['action'],r['lead'],h,800,h*800])
assert sum(r[2] for r in priority)==100
priority.append(['reserve','separate holders, translation and corrections',100,800,80000])
# Preserve all of science-staff, including file preparation, budgets and corrections.
with open('evidence/portfolio.csv') as f:
    science,=[r for r in csv.DictReader(f) if r['source']=='science-staff']
priority.append(['research_review','host and research institutions',int(science['units']),'',int(science['amount_czk'])])
save('first','item lead hours uniform_czk_per_hour value_czk',priority)
assert sum(r[4] for r in priority)==359200 and sum(r[2] for r in priority)==388
print('First offer plus narrow review:',5112000+359200)
