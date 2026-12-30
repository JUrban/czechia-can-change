"""Parse public transport statistics and run transparent fare scenarios."""
from pathlib import Path
import re,csv,sys
from decimal import Decimal as D
from clinic_routes import write

years=range(2020,2026)
regions='Praha Středočeský Jihočeský Plzeňský Karlovarský Ústecký Liberecký Královéhradecký Pardubický Vysočina Jihomoravský Olomoucký Zlínský Moravskoslezský'.split()
labels='Praha Stredocesky Jihocesky Plzensky Karlovarsky Ustecky Liberecky Kralovehradecky Pardubicky Vysocina Jihomoravsky Olomoucky Zlinsky Moravskoslezsky'.split()
def decimals(line):
    a=[D(x.replace(' ','').replace(',','.')) for x in re.findall(r'\b\d{1,3}(?: \d{3})*,\d\b',line)]
    assert len(a)==6,line
    return a
def whole(line):
    a=[int(x.replace(' ','')) for x in re.split(r'\s{2,}',re.sub(r' (?:Regional|Municipality|State|Total).*$', '', line.strip())) if re.fullmatch('[0-9 ]+',x)]
    assert len(a)==6,line
    return a

def read_yearbook():
    pages=Path('.cache/CZYB25.txt').read_text().split(chr(12))
    def page(i):
        return [s for s in pages[i-1].splitlines() if s.strip()]
    fund=page(32)
    subsidy=page(33)
    lines=page(66)
    sections=[]
    for category,indices in [('investment',[20,22,23,24,25,26]),('maintenance',range(34,40)),('SFDI_investment',range(47,53))]:
        for mode,i in zip(['rail','road','water','air','cycle' if category.startswith('SFDI') else 'pipeline','total'],indices):
            sections.extend((y,category,mode,'CZK_m',n) for y,n in zip(years,decimals(fund[i])))
    for item,i in zip('bus_regions bus_municipal bus_total rail_state rail_regions rail_total total'.split(),[7,8,9,11,12,14,15]):
        sections.extend((y,'subsidy',item,'CZK_m',n) for y,n in zip(years,whole(subsidy[i])))
    for item,i in zip(['all','national','national_IDS','international'],[33,35,36,37]):
        sections.extend((y,'rail_passengers',item,'thousand',n) for y,n in zip(years,decimals(lines[i])))
    write('cz-transport','year series item unit value',sections)
    dep,arr,local,checks={},{},{},{}
    for k,reg in enumerate(regions):
        raw=page(108+3*k)
        assert any(labels[k] in s for s in raw[:6])
        for end,store in [('Departures -',dep),('Arrivals -',arr)]:
            j=next(i for i,s in enumerate(raw) if end in ' '.join(s.split()))
            for i,y in enumerate(years):
                checks[reg,y,end]=decimals(raw[j])[i]
            others=[n for n in range(14) if n!=k]
            entries=[s for s in raw[:j] if len(re.findall(r',\d\b',s))>=6][-13:]
            for t,entry in zip(others,entries,strict=True):
                assert labels[t] in entry,entry
                for y,value in zip(years,decimals(entry)):
                    key=(reg,regions[t],y) if store is dep else (regions[t],reg,y)
                    store[key]=value
        a=next(i for i,s in enumerate(raw) if 'within the region by rail (thous.' in s)
        observations=[decimals(s) for s in raw[a:a+12] if len(re.findall(r',\d\b',s))>=6]
        assert len(observations)>=2,reg
        for y,r,b in zip(years,*observations[:2]):
            local[reg,y]=r,b
    assert len(dep)==len(arr)==14*13*6
    write('rail-flows','origin destination year departing_thousand arriving_thousand',[
        [*k,v,arr[k]] for k,v in sorted(dep.items())])
    write('regional-travel','region year rail_within_thousand bus_within_thousand rail_out_thousand rail_in_thousand',[
        [reg,y,*local[reg,y],checks[reg,y,'Departures -'],checks[reg,y,'Arrivals -']] for reg in regions for y in years])
    print('Rail matrix cells',len(dep),'nonmatching mirrored reports',sum(dep[k]!=arr[k] for k in dep))
    print('National reported minus sum of regional rail flows (thousands)')
    for y,c,i,_,n in sections:
        if c=='rail_passengers' and i=='national':
            total=sum(local[reg,y][0]+checks[reg,y,'Departures -'] for reg in regions)
            print(y,n-total)

def quarterlies():
    from openpyxl import load_workbook
    out=[]
    for yr in [2025,2026]:
        for source,spec in [('CZMOVE',[(5,'rail_passengers','thousands'),(6,'rail_pkm','millions'),
                                      (7,'rail_tonnes','thousands'),(24,'rail_tkm','millions')]),
                            ('CZB',[(12,'PSO_bus_passengers','thousands'),(23,'PSO_bus_pkm','millions')]),
                            ('CZF',[(5,'road_tonnes','thousands'),(17,'road_tkm','millions')])]:
            key=source+str(yr%100)+('Q' if source!='CZMOVE' else '')
            with open('.cache/'+key,'rb') as raw:
                src=list(load_workbook(raw,read_only=True,data_only=True).worksheets[0].values)
            for i,var,scale in spec:
                row=src[i-1]
                nums=[round(D(str(v)),7) for v in row[1:4]]
                if yr==2026:assert row[4] in (0,None)
                if yr==2025:nums.append(round(D(str(row[4])),7))
                assert abs(sum(nums)-D(str(row[5])))<D('.001'),(key,i,row)
                for q,v in enumerate(nums,1):
                    out.append([key,i,yr,q,var,scale,v])
    write('transport-quarterly','source row year quarter series unit value',out)
    for var in sorted(set(r[4] for r in out)):
        a,b=[sum(r[-1] for r in out if r[4]==var and r[2]==year and r[3]<=3)for year in [2025,2026]]
        print(var,round(a,2),round(b,2),round((b/a-1)*100,2))

def scenario():
    # Use one-way sales and integer fares net of any commercial promotion.
    # Gross ticket prices. The separate operator balance is modelled on a consistent net-of-tax basis.
    options=[]
    for fare in (40,80,120):
        for growth in (0,5,10,20):
            base=100000
            extra=base*growth//100
            old=base*fare//2
            new=(base+extra)*3*fare//4
            add=new-old
            options.append([fare,base,growth,extra,old,new,add,round(D(add)/extra,2) if extra else '',
                            round(D(1600000000)*base/add,2)])
    write('discounts','fare_gross_czk baseline_singles pct_volume_change extra_singles old_reimbursement new_reimbursement additional_czk czk_per_added_single base_singles_at_1_6bn',options)
    book=[]
    for case,paid,claims,other,part in [('Initial',40000,40000,0,0),('Discount rises',20000,60000,0,0),
                                        ('Other tariff',20000,60000,12000,8000)]:
        gross=150000
        income=paid+claims+other+part
        balance=gross-income-1200+800-1600
        book.append([case,gross,paid,claims,other,part,1200,800,1600,balance])
    write('bus-balance','case remuneration ids_traveller ids_claim other_traveller other_claim commissions_in commissions_out_and_costs penalties monthly_balance',book)
if __name__=='__main__':
    if '--raw' in sys.argv:
        read_yearbook()
        quarterlies()
    scenario()
