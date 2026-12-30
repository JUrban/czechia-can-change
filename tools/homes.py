"""Indicators for the housing chapters. Use the reviewed source manifest in a fresh cache."""
import csv, json
from itertools import product
from pathlib import Path
from decimal import Decimal as D
from openpyxl import load_workbook

def save(name, cols, rows):
    with open('evidence/'+name+'.csv','w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(cols.split())
        writer.writerows(rows)
    print(name,len(rows))

def workbook(k,tab):
    with open('.cache/'+k,'rb') as f:
        w=load_workbook(f,read_only=True,data_only=True)
        return list(w[tab].values)

def euro(k):
    d=json.loads(Path('.cache',k).read_text(),parse_float=D)
    dims=[sorted(d['dimension'][key]['category']['index'],key=d['dimension'][key]['category']['index'].get)
          for key in d['id']]
    assert list(map(len,dims))==d['size']
    for i,coords in enumerate(product(*dims)):
        item=dict(zip(d['id'],coords))
        if str(i) not in d['value']:continue
        if item.get('sex','T')!='T' or item.get('purchase','TOTAL')!='TOTAL':continue
        if item.get('age','TOTAL') not in ('TOTAL','Y_LT18','Y_GE65','Y18-64'):continue
        if item.get('hhcomp','TOTAL') not in ('TOTAL','A1_DCH','A1'):continue
        yield [k,item['geo'],item['time'],item['unit'],item.get('rskpovth','TOTAL'),
               item.get('age','TOTAL'),item.get('hhcomp','TOTAL'),item.get('tenure','TOTAL'),
               d['value'][str(i)],d.get('status',{}).get(str(i),'')]

eu=[r for k in ['EUHT','EUHTR','EUHCR','EUHP','EUHTEN','EUHH','EUHA','EUSH'] for r in euro(k)]
save('housing-eu','source country year unit income age household tenure value flag',eu)
# Within each year combine rounded rates and person shares. Standardise in both directions.
h={(k,g,y,t):D(v) for k,g,y,u,p,a,c,t,v,_ in eu if p==a==c=='TOTAL' and k in ('EUHT','EUHTEN')}
tenures=['OWN_L','OWN_NL','RENT_MKT','RENT_FR']
results=[]
for yr in range(2014,2026):
    y=str(yr)
    for rates,mix in product(['CZ','NL'],repeat=2):
        shares=[h['EUHTEN',mix,y,t] for t in tenures]
        assert abs(sum(shares)-100)<=D('0.2')
        parts=[s*h['EUHT',rates,y,t]/sum(shares) for s,t in zip(shares,tenures)]
        result=sum(parts)
        results.append([yr,rates,mix,*[round(x,5) for x in parts],round(result,5),
                        h['EUHT',rates,y,'TOTAL'] if mix==rates else ''])
save('tenure-mix','year rates_from shares_from owner_loan_pp owner_clear_pp market_rent_pp other_rent_pp derived_pct reported_pct',results)
for r in results[-4:]:print(*r)
sg=[]
for k in ['SGSTO','SGHDBT']:
    d=json.loads(Path('.cache',k).read_text())['Data']
    for row in d['row']:
        for obs in row['columns']:
            if 2014<=int(obs['key'])<=2025:
                sg.append([k,d['id'],row['rowText'],row['uoM'],obs['key'],obs['value']])
save('sg-households','source table_id measure unit year value',sg)

def region(name):
    name=name.strip()
    if name in ['Hlavní město Praha','Hl. m. Praha']:return 'Praha'
    return name.removeprefix('Kraj ').removesuffix(' kraj')
def series(rows,start,keep_gap=False):
    values={region(r[1]):r[2] for r in rows[start+2:start+16]}
    assert len(values)==14
    gap=rows[start][2]-sum(values.values())
    if keep_gap:
        assert gap>=0
        values['National residual']=gap
    else:assert gap==0
    values['Česko']=rows[start][2]
    return values

starts=[]
for year in [2025,2026]:
    x,y=[workbook(k,str(year)) for k in ['CZMSTART','CZMDONE']]
    for month in range(1,13 if year==2025 else 11):
        n=5+16*(month-1)
        assert x[n][0]==y[n][0]
        if month==10:assert 'říjen' in x[n][0]
        a,b=series(x,n,True),series(y,n,True)
        for reg in a:starts.append((year,month,reg,a[reg],b[reg]))
save('construction-ytd','year through_month region started completed_office',starts)

annual=workbook('CZFDONE','od roku 2020')
mun=workbook('CZTDONE','roky')
data=[r for r in mun[4:] if str(r[0]).isnumeric()]
assert len(data)==6274
towns=[]
selected=[]
for i,yr in enumerate(range(2020,2026)):
    pos=5+16*i
    assert int(annual[pos][0])==yr
    idx=27+i
    assert str(mun[2][idx]).startswith(str(yr))
    base=series(annual,pos)
    assert base['Česko']==mun[3][idx]
    for reg,total in base.items():
        subset=[r[idx] for r in data if reg=='Česko' or region(r[3])==reg]
        assert all(type(v)==int or v in ('x','-') for v in subset)
        volumes=sorted([v for v in subset if type(v)==int],reverse=True)
        gaps={(2022,'Středočeský'):-1,(2022,'Jihočeský'):1}
        assert sum(volumes)-total==gaps.get((yr,reg),0)
        towns.append((yr,reg,total,sum(volumes),len(volumes),subset.count('-'),subset.count('x'),sum(volumes[:5])))
    for r in data:
        if r[0] in [554782,582786,554961,554804,554821,567027]:
            selected.append([yr,r[0],r[1],region(r[3]),r[idx]])
save('construction-sites','year region published completed_sum numeric_rows dash_rows x_rows largest_five',towns)
save('selected-cities','year code city region completed',selected)
mort=workbook('CZMORX','EN')
loans=[]
for n,q in enumerate(mort[1][1:],1):
    if not q:continue
    assert 'Q' in q
    loans.append([q]+[mort[r-1][n] for r in (3,7,16,19,20,23,27,31,35)])
save('mortgages','quarter volume_czk_bn count_thousands size_czk_m maturity_yr fixation_yr ltv_pct dti_years dsti_pct net_monthly_income_czk_thousands',loans)
