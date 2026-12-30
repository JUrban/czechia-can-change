"""Early education policy review. Reproducible public aggregates and synthetic service tests."""
import csv, re, calendar
from decimal import Decimal as D
from itertools import product
from pathlib import Path
from lxml import html
import care_first
from power import raw,save

def table(key,index=0):
    page=html.fromstring((raw/key).read_text(encoding='cp1250' if key.startswith('KIR') else 'utf8'))
    t=page.xpath('//table')[index]
    return [[' '.join(c.text_content().split()) for c in r.xpath('./td|./th')] for r in t.xpath('.//tr')]

def schools():
    age,sex,totals,kind=[table(k,1)[5:] for k in ['KIRAGE','KIRGIRL','KIRFIN','KIRTYPE']]
    assert len(age)==len(sex)==75 and len(totals)==45 and len(kind)==35
    for k in ['KIRAGE','KIRGIRL','KIRFIN','KIRTYPE']:
        assert '2025/2026' in (raw/(k+'.txt')).read_text().splitlines()[:4]
    groups=[]
    for i in range(15):
        name,code=age[5*i][-12:-10]
        assert code==totals[i][-19]==sex[5*i][-11]
        bounds=[]
        for j in range(2):
            data=age if j==0 else sex
            vals=[list(map(int,r[-10:])) for r in data[5*i:5*i+5]]
            assert all(row[1]==sum(row[2:5]) and row[0]==row[1]+sum(row[5:]) for row in vals)
            assert all(x==sum(v) for x,*v in zip(*vals))
            all_rows,enrolled,denied,pending,stopped=vals
            counts=list(map(int,totals[i][-18:]))
            assert [r[0] for r in vals]==[counts[k+j] for k in [0,2,10,14,16]]
            assert all(int(totals[i+15][k])+int(totals[i+30][k])==counts[k] for k in range(-18,0))
            bounds.append([denied[0],denied[1],counts[12+j]])
            if j==0:
                row=[code,name,*[v[0] for v in vals],*[v[1] for v in vals],counts[12],counts[4]]
        a,g=bounds
        # Aggregated intervals by sex, tighter than ignoring this shared dimension.
        bounds=[g,[x-y for x,y in zip(a,g)]]
        assert all(0<=u<=n and 0<=c<=n for n,u,c in bounds)
        groups.append(row+[sum(max(0,u+c-n) for n,u,c in bounds),sum(min(u,c) for n,u,c in bounds)])
    for i in range(2,14):assert sum(r[i] for r in groups[1:])==groups[0][i]
    groups[0][-2:]=[sum(r[i] for r in groups[1:]) for i in [-2,-1]]
    print('National',groups[0])
    columns='area name all enrolled refused pending stopped under3 under3_enrolled under3_refused under3_pending under3_stopped catchment_refused catchment_enrolled overlap_low overlap_high'
    save('care-admissions',columns,groups)
    for i in range(5):
        for j in range(10):
            assert sum(int(kind[i+offset][j-10]) for offset in range(5,35,5))==int(age[i][j-10])==int(kind[i][j-10])
    print('Municipal founders',kind[10][-10],kind[12][-10])
    save('care-founders','founder all enrolled refused pending stopped',
         [[kind[i][-11]]+[int(r[-10]) for r in kind[i:i+5]] for i in [0,10,15,25,30]]+
         [['MŠMT a jiný resort']+[int(kind[5+j][-10])+int(kind[20+j][-10]) for j in range(5)]])

def attendance():
    data=[]
    for days in [(0,1,2),(1,2,3),(0,2,4),(0,1,2,3),(0,1,2,3,4)]:
        for month,session in product(range(1,13),[5,7,8,9,10]):
            count=sum(d.weekday() in days for d in calendar.Calendar().itermonthdates(2027,month) if d.month==month)
            hours=count*session
            data.append([''.join(str(k+1) for k in days),month,session,count,hours,max(0,hours-120),max(0,hours-150)])
    save('care-calendar','weekdays month hours_per_day days hours over_120 over_150',data)
    money=[]
    for year,wage in [(2026,22400),(2027,24900)]:
        daily=wage*4//261
        for per_week,n,asked in product(range(1,6),range(1,24),[300,500]):
            if n>per_week*4+min(3,per_week):continue
            maximum=daily*(D('1.10') if per_week<=3 else D(1))
            amount=min(maximum,asked)*n
            council=min(amount,daily*n)
            money.append([year,wage,per_week,n,asked,daily,maximum,amount,council,amount-council])
    save('care-fees','year wage days_per_week days price_before_cap town_base fee_limit invoice town_payment family_balance',money)
    expenses=[]
    for base,risk,count in product([280,350,420],[0,20,40],[4,6,8,12]):
        cost=base*D(100+risk)/100
        extra=2*2*20
        total=extra*cost
        other=290*20*count
        expenses.append([base,risk,count,extra,total,round(total/(20*count),2),other,total-other])
    save('care-shifts','loaded_hour cover_pct daily_users extra_hours additional_czk czk_per_day alternative_czk difference_czk',expenses)
    budget=[]
    for families,months,amount,later in product([1000,10000],[1,3],[8000,12000],[0,50,100]):
        gross=families*months*amount
        budget.append([families,months,amount,later,gross,gross*later//100,gross*(100-later)//100])
    save('care-allowance','households months monthly_czk displaced_pct early_cash_czk later_reduction_czk lifetime_addition_czk',budget)

def dutch():
    data=[]
    for y in [2026,2027]:
        k='KINL'+str(y)[2:]
        maximum=D(table(k)[1][1].strip('€ ').replace(',','.'))
        rates=[r for r in table(k,1) if r[0][0] in '€0123456789']
        for i,r in enumerate(rates):
            l,h=(int(re.sub(r'[^0-9]','',a) or 0) for a in r[:2])
            a,b=(D(v.replace(',','.').strip('%')) for v in r[2:])
            assert (i==0 and l==0) or l==data[-1][2]+1
            data.append([y,l,h or '',a,b,maximum])
        assert data[-1][2]==''
    save('care-dutch','year lower_eur upper_eur first_pct further_pct day_cap_eur_hour',data)

def singapore():
    pages=(raw/'KISGGR.txt').read_text().split('\f')
    rates=[]
    for i,page in enumerate(pages[:8]):
        service=['child','infant'][i//4]
        hours=['full','half','flex1','flex3'][i%4]
        numbers=[[int(s.replace(',','')) for s in re.findall(r'\$([0-9,]+)',row)] for row in page.splitlines() if '$' in row]
        assert [len(row) for row in numbers]==[7,11,11,11,11,11,11,5,1]
        for j in [0,1]:
            low=0
            for line in numbers[:7]:
                high=line[j if len(line)==7 else (j*2+1)]
                if len(line)==11:assert line[j*2]==low
                rates.append([service,hours,2026+j,low,high,*line[-3:]])
                low=high+1
            assert numbers[7][j]+1==low
            rates.append([service,hours,2026+j,low,'',numbers[7][-1],0,''])
    save('care-singapore','service programme year hhi_from_sgd hhi_to_sgd basic_sgd additional_max_sgd minimum_payment_sgd',rates)

if __name__=='__main__':
    care_first.check()
    with Path('research/care/formal.csv').open() as stream:
        r=csv.reader(stream)
        save('care-formal',' '.join(next(r)),r)
    schools()
    attendance()
    dutch()
    singapore()
