"""Inputs to the comparative policy review. Run on the documented vintage."""
from pathlib import Path
import re,subprocess
from decimal import Decimal as D, ROUND_HALF_UP
from power import save,raw
from roads import read

def government():
    pages=subprocess.check_output(['pdftotext','-layout',raw/'RVGOVR','-']).decode().split('\f')
    reports=[]
    for n in range(3,36,2):
        s=' '.join(pages[n-1].split())
        sector=re.search(r'vlády / (.*?) \d+ 2\. SROVNÁNÍ',s)[1]
        pairs=[]
        for label in ('Celkem položek','Splněno','V procesu plnění','Nezahájeno'):
            m=re.search(label+r' (\d+) \([\d,]+ %\) (\d+) \([\d,]+ %\)',s)
            assert m,(n,label)
            pairs.append(list(map(int,m.groups())))
        for col,period in enumerate(['June','December']):
            t,f,w,b=[x[col] for x in pairs]
            assert t==f+w+b,(n,period,t,f,w,b)
            reports.append([n,sector,period,t,f,w,b])
    for period in ['June','December']:
        print(period,[sum(x[j] for x in reports if x[2]==period) for j in range(3,7)])
    save('review-programme','pdf_page portfolio period total completed in_progress unstarted',reports)

def rnd(x):return int(x.quantize(D('1'),rounding=ROUND_HALF_UP))
def outcomes():
    ri={(r['year'],r['code']):(D(r['positive']),D(r['linked_colonoscopy'])) for r in read('screening-followup')}
    n,c=ri['2024','CZ']
    examples=[]
    for year,region in [('2013','CZ'),('2019','CZ'),('2024','CZ041')]:
        p,l=ri[year,region]
        examples.append([year,region,p,l,round(100*l/p,3),round(100*(l/p-c/n),3),rnd(n*l/p-c)])
    print(examples)
    save('review-reach','year code positive linked pct change_pp extra_if_matched',examples)
    funding=[]
    # Alternative use of the existing referral allocation. 2,400 per group.
    for per_hour in [650,850]:
        for pp in [0,2,5,8,11]:
            added=2400*pp//100
            for per_case in [4000,8000,12000]:
                fixed=1200*per_hour
                total=fixed+added*per_case
                funding.append([2400,1200,per_hour,pp,added,per_case,fixed,total,round(D(total)/added,2) if added else ''])
    save('review-care','offered hours czk_per_hour improvement_pp additional per_case_czk staff_czk total_czk per_increment_czk',funding)

def retirement():
    examples=[]
    for year in range(1965,1991):
        m=min(24,year-1965)
        for pension in [18000,22000,26000]:
            examples.append([year,65+m//12,m%12,m,pension,m*pension*1000])
    save('review-age','birth_year years months months_above_65 assumed_pension_czk gross_1000_czk',examples)

if __name__=='__main__':
    government()
    outcomes()
    retirement()
def return_points():
    results=[]
    for daily in [100,300,800]:
        for mode,seconds,space,capital,service in [('staff',12,30000,0,0),('machine',3,45000,450000,45000)]:
            units=daily*300
            hours=D(units*seconds)/3600
            cost=hours*300+space+capital//5+service
            results.append([mode,daily,units,seconds,300,hours,space,capital,service,cost,round(cost/units,3)])
    save('review-shop','mode daily units seconds hourly_czk hours space_czk capital_czk annual_service_power_czk annual_czk per_unit_czk',results)

if __name__=='__main__':return_points()
