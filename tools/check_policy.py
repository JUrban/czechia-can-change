"""Independent identities for the first policy papers and comparison cases."""
from decimal import Decimal as D

def validate(read, raw=False):
    programmes=read('review-programme')
    assert len(programmes)==34
    assert len({r['portfolio'] for r in programmes})==17
    for period,totals in [('June',[974,192,773,9]),('December',[1016,341,673,2])]:
        group=[r for r in programmes if r['period']==period]
        assert len({r['portfolio'] for r in group})==17
        assert set(int(r['pdf_page']) for r in group)==set(range(3,36,2))
        assert [sum(int(r[k]) for r in group) for k in ('total','completed','in_progress','unstarted')]==totals
        assert all(int(r['total'])==sum(int(r[k]) for k in ('completed','in_progress','unstarted')) for r in group)
    clinical={(r['year'],r['code']):(int(r['positive']),int(r['linked_colonoscopy'])) for r in read('screening-followup')}
    n,c=clinical['2024','CZ']
    assert (n,c)==(61695,35702)
    assert len(read('review-reach'))==3
    for r in read('review-reach'):
        p,l=clinical[r['year'],r['code']]
        assert (p,l)==(int(r['positive']),int(r['linked']))
        assert abs(float(r['pct'])-100*l/p)<=0.00051
        assert abs(float(r['change_pp'])-100*(l/p-c/n))<=0.00051
        assert int(r['extra_if_matched'])==round(l*n/p)-c=={'2013':5174,'2019':2526,'2024':3080}[r['year']]
    budget=next(r for r in read('scenario') if r['purpose']=='Referral coordination')
    assert int(budget['units'])*int(budget['czk_per_unit'])==780000
    assert len(read('review-care'))==30
    for r in read('review-care'):
        assert int(r['offered'])==2*int(r['hours'])==2400
        count=int(r['additional'])
        assert count==24*int(r['improvement_pp'])
        fixed=int(r['czk_per_hour'])*1200
        assert fixed==int(r['staff_czk'])
        total=fixed+int(r['per_case_czk'])*count
        assert total==int(r['total_czk'])
        assert abs(float(r['per_increment_czk'])-total/count)<=.0051 if count else r['per_increment_czk']==''
    assert len(read('review-age'))==78
    for r in read('review-age'):
        delta=min(24,int(r['birth_year'])-1965)
        assert delta==int(r['months_above_65'])==(int(r['years'])-65)*12+int(r['months'])
        assert delta*1000*int(r['assumed_pension_czk'])==int(r['gross_1000_czk'])
    points=read('review-shop')
    assert len(points)==6
    for r in points:
        number=int(r['daily'])*300
        assert number==int(r['units'])
        assert D(r['hours'])*3600==int(r['seconds'])*number
        fixed,variable={'staff':(30000,1),'machine':(180000,0.25)}[r['mode']]
        assert fixed+number*variable==int(r['annual_czk'])
        assert abs(float(r['per_unit_czk'])-fixed/number-variable)<.00051
    print('Programme accounts, historical comparisons, clinical budgets, cohort months and return costs checked.')
