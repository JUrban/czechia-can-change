"""Illustrative arithmetic for SFPI OPST. This is not a subsidy or underwriting calculator."""
import csv
from decimal import Decimal as D, ROUND_HALF_UP

def model(r):
    name=r['case']
    m={k:D(v) for k,v in r.items() if k!='case'}
    units=m['units']
    space=units*m['area_m2']
    cost=m['eligible_m']*1000000
    grant=m['grant_pct']*cost/100
    loan=m['loan_pct']*cost/100
    own=cost-grant-loan+m['other_m']*1000000
    assert (grant+loan)<=cost*D('0.85') and grant<loan
    assert 0<=m['grant_pct']<=(35 if name=='Energy case' else 25)
    assert 1<=m['term_years']<=40 and 1<=m['apr_pct']<=3
    assert m['local_rent_m2']<250 and 122<=m['charged_m2']<=m['local_rent_m2']*D('0.99')
    i=m['apr_pct']/1200
    pay=loan*i/(1-(1+i)**(-12*m['term_years']))
    usable=space*(1-m['loss_pct']/100)
    costs=m['operating_unit']*units
    collected=m['charged_m2']*usable
    gap=collected-costs-pay
    breakeven=(pay+costs)/usable
    bill=m['area_m2']*m['charged_m2']+m['services_unit']
    return [name]+[v.quantize(D('0.01'),rounding=ROUND_HALF_UP) for v in
                   (grant,loan,own,pay,collected,costs,gap,12*gap,breakeven,bill,bill*100/m['net_income'])]

if __name__=='__main__':
    with open('evidence/project-inputs.csv') as src, open('evidence/project-cash.csv','w') as dst:
        out=csv.writer(dst,lineterminator='\n')
        out.writerow('case grant loan own monthly_payment monthly_receipts monthly_operating monthly_net annual_net break_even_m2 monthly_bill pct_income'.split())
        for row in csv.DictReader(src):out.writerow(model(row))
