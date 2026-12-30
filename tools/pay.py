"""Tax and benefit paper. Illustrations in Q4 2026 parameters, no individual records."""
from decimal import Decimal as D
from math import ceil
import re
from lxml import html
from power import raw, sheet, num, save
from tax_review import compare

def rents():
    page=html.fromstring((raw/'TXCZBD').read_text(encoding='cp1250'))
    groups=[t.xpath('.//tr')[2:] for t in page.xpath('//table') if len(t.xpath('.//tr'))==79]
    assert len(groups)==2
    data=[]
    for group,trs in zip(['standard','all_vulnerable'],groups):
        for tr in trs:
            region,district,*charges=[' '.join(c.text_content().split()) for c in tr.xpath('./td|./th')]
            vals=[int(''.join(re.findall(r'\d+',v))) for v in charges]
            assert len(vals)==5 and min(vals)>0
            data.append([group,region,district,*vals])
    assert len(set((row[0],row[2]) for row in data))==154
    save('pay-rents','group region district one two three four five_plus',data)
    return {row[2]:(row[3],data[77+i][4],row[4]) for i,row in enumerate(data[:77])}

def payroll(gross,parent=False,minimum=22400,exempt=False):
    # All pay levels chosen so that health charges are integral.
    assert gross%200==0 and 14000<=gross<=60000
    assert not parent or gross>=26000
    social=ceil(D('.071')*gross)
    health=gross*45//1000
    supplement=0 if exempt else ceil(D('.135')*max(0,minimum-gross))
    tax=max(0,gross*15//100-2570-1267*parent)
    net=gross-social-health-supplement-tax
    # Employer charges before employer-wide rounding and for ordinary-risk posts.
    return social,health,supplement,tax,net,round(gross*D('1.338'),2)

def credit(g):
    return min(D(600),D('.05')*g,D('.05')*max(0,38000-g))

def benefits(pay,rent,ceiling,parent,extra=0,ungated=False):
    # Both single and parent scenarios remain above 1.6 times the living minimum.
    living=D([5500,8050,8490][parent])
    support=2500 if parent else 0
    wage=D(pay)+extra
    income=wage+support
    assert income>D('1.6')*living
    housing_cost=min(rent,ceiling)+[2300,3920,2800][parent]
    required=income*D('.3')+max(0,income-2*living)*D('.1')
    housing=max(0,housing_cost-required)
    child=0 if not parent else min(D(1000),max(0,1000*(4-income/living)))
    excess=income-D('1.6')*living
    potential=max(0,D('.4')*max(0,wage-excess)-D('.3')*excess)
    work=potential if (child+housing>0 or ungated) else 0
    total=ceil(work+housing+child)
    return income,housing_cost,required,housing,child,potential,work,total

def cases(caps):
    payments=[]
    for g in range(14000,42001,200):
        for who,kid,exempt in [('regular',False,False),('exempt_minimum',False,True),('parent',True,False)]:
            if kid and g<26000:continue
            payments.append([who,g,*payroll(g,kid,exempt=exempt),credit(g)])
    save('pay-wages','case gross social health topup tax net employer_base_cost proposed_credit',payments)
    results=[]
    for kid in [0,1,2]:
        for g in range(26000 if kid else 14000,42001,200):
            net=payroll(g,bool(kid))[4]
            for rent in (4250,10000,16000):
                district='Praha'
                inc,hc,req,h,child,pot,work,total=benefits(net,rent,caps[district][int(kid)],kid)
                subsidy=credit(g)
                ungated=benefits(net,rent,caps[district][int(kid)],kid,ungated=True)[-1]
                counted=benefits(net,rent,caps[district][int(kid)],kid,extra=subsidy)[-1]
                results.append([['regular','parent14','parent16'][kid],g,net,rent,inc,hc,req,h,round(D(child),4),pot,work,total,inc+total,ungated-total,subsidy,subsidy+counted-total])
    save('pay-households','case gross net rent assessed_income housing_cost required housing child potential_work work benefit resources ungated_gain credit_excluded_gain credit_counted_gain',results)
    sensitivity=[]
    for district,limits in caps.items():
        for kid,g in [(False,22400),(False,26000),(1,26000),(2,26000)]:
            net=payroll(g,bool(kid))[4]
            up=payroll(g+1000,bool(kid))[4]
            before,after=[benefits(w,10000,limits[int(kid)],kid) for w in [net,up]]
            sensitivity.append([district,['regular','parent14','parent16'][kid],g,limits[int(kid)],before[1],before[-1],after[-1],up-net+after[-1]-before[-1]])
    save('pay-districts','district case gross ceiling housing_cost benefit_before benefit_after gain',sensitivity)

def timing(caps):
    out=[]
    for plus in [400,1000]:
        n=payroll(22400)[4]
        delta=payroll(22400+plus)[4]-n
        for rent in (4250,10000):
            cap=caps['Praha'][0]
            old=benefits(n,rent,cap,False)[-1]
            for months in range(4):
                average=D(3*n+months*delta)/3
                new=benefits(average,rent,cap,False)[-1]
                out.append([plus,rent,months,n,delta*months,round(average,5),old,new,delta*months+3*(new-old)])
    save('pay-timing','raise_gross rent higher_months base_net net_gain_period mean_net original_award new_award gain_after_three_awards',out)

def distribution():
    count=num(sheet('TXA25').active['E11'].value)*1000
    assert count==num(sheet('TXA24').active['E11'].value)*1000==3694100
    areas=[]
    for row in list(sheet('TXB3').active.values)[10:18]:
        n=sum(num(x) for x in row[3:7])
        size=sum(num(x) for x in row[3:13])
        areas.append([row[2],row[1],size,n,round(100*n/size,4)])
    assert abs(sum(r[2] for r in areas)-100)<D('.001')
    save('pay-areas','code area national_share_pct national_low_pct within_area_up_to_30000_pct',areas)
    bands=[]
    for nr,r in enumerate(list(sheet('TXA11').active.values)[10:42],11):
        points=list(map(int,re.findall(r'\d+',r[1])))
        low=0 if nr==11 else points[0]
        high=points[-1] if nr!=42 else None
        bands.append([nr,low,high,*map(num,r[3:6])])
    save('pay-distribution','row low high total_pct male_pct female_pct',bands)
    all_costs=[]
    for maximum,start,end in [(600,26000,38000),(600,30000,54000),(300,30000,54000)]:
        def payment(gross):
            if start==26000:return credit(gross)
            return min(D(maximum),D(maximum)*gross/12000,D(maximum)*max(0,end-gross)/(end-start))
        amounts=[]
        for growth in [0,5,10]:
            for nr,l,h,pct,_,_ in bands:
                scale=D(100+growth)/100
                a,b=l*scale,(h or l)*scale
                # Open top band is entirely above the credit range at all three growth rates.
                points=[a,b]+[D(k) for k in (12000,start,end) if a<k<b]
                money=[payment(v) for v in points]
                monthly=[min(money),payment((a+b)/2),max(money)]
                total=[round(v*count*pct*12/100) for v in monthly]
                amounts.append([growth,nr,*monthly,*total])
        if start==26000:
            save('pay-cost','pay_growth_pct row low_czk midpoint_czk high_czk annual_low_czk annual_midpoint_czk annual_high_czk',amounts)
        for pct in [0,5,10]:
            total=[sum(r[j] for r in amounts if r[0]==pct) for j in [5,6,7]]
            all_costs.append([maximum,start,end,pct,*total])
    save('pay-options','max_czk taper_from taper_end pay_growth_pct annual_low_czk annual_midpoint_czk annual_high_czk',all_costs)

def international():
    save('pay-wedge','year percent_own_average cz_pct nl_pct eu27_simple_pct cz_minus_nl_pp cz_minus_eu_pp',compare())
    # Annual Dutch point examples before final assessment rounding.
    rows=[]
    for wage,allowance in [(24000,129),(25000,129),(30000,126),(31000,114),(32000,103),(33000,91),(35000,69),(36000,57),(46000,0),(47000,0)]:
        tax=D('.3575')*min(38883,wage)+D('.3756')*max(wage-38883,0)
        general=D(3115)-D('.06398')*max(0,wage-29736)
        if wage<=25845:job=996+D('.31009')*(wage-11965)
        elif wage<=45592:job=5300+D('.01950')*(wage-25845)
        else:job=5685-D('.06510')*(wage-45592)
        net=wage-max(0,tax-general-job)
        rows.append([wage,tax,general,job,net,allowance,net+allowance*12])
    save('pay-dutch','annual_eur tax_and_insurance general_credit work_credit net_annual healthcare_month_approx with_health_annual_approx',rows)
    rows=[]
    for wage in range(400,1651,50):
        employee=3*max(0,wage-500)//5 if wage<=750 else wage//5
        total=(17*wage+50)//100+employee
        rows.append([wage,total,employee,total-employee,wage-employee,wage+total-employee])
    save('pay-singapore','monthly_sgd cpf_total cpf_employee cpf_employer cash wage_and_employer_cpf',rows)

if __name__=='__main__':
    caps=rents()
    cases(caps)
    timing(caps)
    distribution()
    international()
