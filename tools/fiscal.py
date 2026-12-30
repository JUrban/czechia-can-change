"""Build the fiscal tables using the reviewed source vintage, with no live requests."""
from itertools import product
from pathlib import Path
import csv, json
from openpyxl import load_workbook

def write(name, columns, rows):
    with open('evidence/'+name+'.csv','w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(columns.split())
        writer.writerows(rows)

def eurostat(key, field):
    d=json.loads(Path('.cache',key).read_bytes())
    cats={k:v['category'] for k,v in d['dimension'].items()}
    dims=[sorted(cats[k]['index'],key=cats[k]['index'].get) for k in d['id']]
    assert list(map(len,dims))==d['size']
    for pos,values in enumerate(product(*dims)):
        item=dict(zip(d['id'],values))
        assert item['freq']=='A' and item['sector']=='S13' and item['unit']=='PC_GDP'
        if key=='EUCOF':assert item['na_item']=='TE'
        elif item['na_item'] not in ['B9','P51G','D41PAY','GD']:continue
        if str(pos) not in d['value']:continue
        code=item[field]
        yield (key,item['geo'],item['time'],code,cats[field]['label'][code],
               d['value'][str(pos)],d.get('status',{}).get(str(pos),''))

for key,field,name in [('EUCOF','cofog99','spending-functions'),('EUFIN','na_item','eu-fiscal')]:
    rows=list(eurostat(key,field))
    write(name,'source country year code measure pct_gdp flag',rows)
    print(name,len(rows),'through',max(r[2] for r in rows))

rows=[]
for key,code in [('IMFBAL','GGXCNL_NGDP'),('IMFDEBT','GGXWDG_NGDP')]:
    raw=json.loads(Path('.cache',key).read_bytes())['values'][code]
    for country in ('CZE','NLD','SGP'):
        for year in range(2014,2026):
            rows.append((key,country,year,code,raw[country][str(year)]))
write('imf-fiscal','source country year code pct_gdp',rows)

def sheet(key, name):
    with open('.cache/'+key,'rb') as f:
        wb=load_workbook(f,read_only=True,data_only=True)
        return list(wb[name].values)

data=sheet('CZEXEC','SR celkem')
lines=['receipts','receipts_eu_fm','receipts_ex_eu_fm','outlays','outlays_eu_fm',
       'outlays_ex_eu_fm','balance','balance_eu_fm','balance_ex_eu_fm']
rows=[]
for y,start in [(2024,2),(2025,6)]:
    assert data[2][start]==y
    for stage,j in enumerate(['approved','revised','actual']):
        x=[r[start+stage] for r in data[4:13]]
        for k in [0,1,2]:assert abs(x[k]-x[k+3]-x[k+6])<1e-6
        for k in [0,3,6]:assert abs(x[k]-x[k+1]-x[k+2])<1e-6
        rows.extend((y,j,lines[i],round(v,6)) for i,v in enumerate(x))
write('state-cash','year stage item czk_bn',rows)

data=sheet('CZPENX','vývoj od roku 2013')
rows=[]
for i,row in enumerate(data):
    if not str(row[2]).startswith('Kumulovaný vývoj'):continue
    year=row[3]
    assert data[i+1][3]=='leden' and data[i+1][14]=='prosinec'
    for m in range(1,13):
        values=[r[m+2] for r in data[i+2:i+7]]
        if year==2026 and m>10:
            assert all(v in [None,'',0] for v in values)
            continue
        income,cost,benefits,admin,balance=values
        residual=round(cost-benefits-admin,6) or 0.0
        # Keep the published components even when the ministry totals do not reconcile.
        assert bool(residual)==(year==2018 and m<=7)
        assert abs(income-cost-balance)<1e-6
        rows.append((year,m,*[round(x,6) for x in values],residual))
assert len(rows)==166
write('pension-cash','year through_month contributions_bn outlays_bn benefits_bn admin_bn balance_bn component_residual_bn',rows)
