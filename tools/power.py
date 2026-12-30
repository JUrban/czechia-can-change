"""Build the electricity evidence from the reviewed public files, offline."""
from decimal import Decimal as D
from itertools import product
from pathlib import Path
import json, csv, re, datetime
from lxml import html
import openpyxl

raw=Path('.cache')
def read(key):return (raw/key).read_text()
def num(x):return D(str(x))
def save(name,fields,rows):
    with open('evidence/'+name+'.csv','w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(fields.split())
        for row in rows:
            writer.writerow([format(v,'f') if isinstance(v,D) else v for v in row])
def sheet(key):
    return openpyxl.load_workbook((raw/key).open('rb'),read_only=True,data_only=True)
def eurostat():
    prices=[]
    volumes=[]
    for n in range(6):
        key='PWU'+str(n)
        d=json.loads(read(key),parse_float=D)
        axes=[]
        for dim in d['id']:
            values=d['dimension'][dim]['category']['index']
            axes.append(sorted(values,key=values.get))
        for i,coords in enumerate(product(*axes)):
            a=dict(zip(d['id'],coords))
            v=d['value'].get(str(i))
            if v is None:continue
            base=[key,a['geo'],a['time']]
            value=[v,d.get('status',{}).get(str(i),'')]
            if n<4:
                band=a['nrg_cons']
                if not (band.startswith(('MWH','KWH','TOT_')) and (band=='TOT_KWH' or '_' in band or '-' in band)):continue
                if a['currency'] not in ['EUR','NAC','PPS']:continue
                prices.append(base+[band,a.get('tax',a.get('nrg_prc')),a['currency']]+value)
            elif (n==4 and a['nrg_bal']=='GEP') or (n==5 and a['siec']=='E7000'):
                volumes.append(base+[a['nrg_bal'],a['siec']]+value)
    save('power-price','source country period band component currency per_kwh flag',prices)
    save('power-volume','source country year balance product gwh flag',volumes)

def singapore():
    obs=[]
    for k in ['PWS0','PWS1','PWS2','PWS3']:
        data=json.loads(read(k))['Data']
        for r in data['row']:
            for c in r['columns']:
                if not 2019<=int(c['key'][:4])<=(2024 if k=='PWS1' else 2026):continue
                obs.append([k,r['seriesNo'],r['rowText'],r['uoM'],c['key'],c['value']])
    save('power-singapore','source series measure unit period reading',obs)
    tables=[list(sh.values) for sh in sheet('PWSGH')]
    rates=[]
    for col,d in enumerate(tables[0][2]):
        if d in ('Apr-20','Jul-20'):d=datetime.datetime.strptime(d,'%b-%y')
        if not isinstance(d,datetime.datetime) or not 2019<=d.year<=2026:continue
        rates.append([str(d.date()),tables[0][4][col],tables[1][4][col]]+[tables[0][i-1][col] for i in [10,12,14,15]])
    save('power-sp','quarter_start domestic_cents_before_tax domestic_cents_with_tax hts_sgd_kw hts_uncontracted_sgd_kw hts_peak_cents hts_offpeak_cents',sorted(rates))
    assert len(rates)==32
    # FY 2026 covers April 2026 through March 2027. Do not book the January instalment as paid.
    lines=read('PWSGB.txt').split('U-Save in FY2026\nHDB Flat Type and Disbursement Month\n')[1].split('Notes\n')[0]
    types=lines.splitlines()[:5]
    amounts=[int(n) for n in re.findall(r'\$(\d+)',lines)]
    assert len(amounts)==45
    save('power-usave','type apr_regular apr_extra jul_regular jul_extra oct_regular oct_extra jan27_regular jan27_extra fy2026_sgd',[[t]+amounts[i::5] for i,t in enumerate(types)])

def netherlands():
    tables=html.fromstring(read('PWNLT')).xpath('//table')
    def data(t):
        result={}
        for tr in tables[t].xpath('.//tr'):
            parts=[' '.join(x.text_content().split()) for x in tr.xpath('./th|./td')]
            if parts and parts[0] in ('2025','2026'):
                result[parts[0]]=[D(v.replace('€','').strip().replace(',','.')) for v in parts[1:]]
        return result
    rate,credit=data(3),data(5)
    assert rate['2025'][0]==rate['2025'][1]==D('.10154')
    save('power-dutch','year eur_kwh_to2900 eur_kwh_to10000 credit_eur',[[k]+v[:2]+credit[k] for k,v in rate.items()])

def czech():
    book=sheet('PWYX')
    gen,cons=list(book['4.5'].values),list(book['4.3'].values)
    a=[]
    for i,code in enumerate(gen[2][1:16],1):
        col=cons[3+i] if i<15 else cons[3]
        a.append([code,col[0]]+[round(num(gen[j-1][i]),6) for j in [4,5,6,7,8,9]]+[round(num(v)/1000,6) for v in col[1:10]])
    save('power-regions','code region gross_gwh brown_coal nuclear renewable gas hard_coal industry energy transport construction farms households services other net_gwh',a)
    src,flow=list(book['3.1'].values),list(book['8.1'].values)
    save('power-flow','period gross_gwh net_generation_gwh import_gwh export_gwh net_import_gwh',[
        [f'2025-{i:02}' if i<13 else '2025']+[round(num(x),6) for x in [src[4][i],src[27][i],flow[16][i],-flow[5][i],flow[4][i]]] for i in range(1,14)])
    save('power-peak','row description mw',[[i,r[0],round(num(r[4]),3)] for i,r in enumerate(book['9.2'].values,1) if 6<=i<=16])
    save('power-points','tariff points mwh',[[r[0].replace(' ',''),r[1],round(num(r[4]),3)] for i,r in enumerate(book['10.6'].values,1) if 19<=i<=29])

def tariffs():
    earlier=list(sheet('PWLX26')['Distribuce'].values)
    later=sheet('PWLX')
    out=[]
    for j,area in enumerate(['ČEZ','EG.D','PRE']):
        t=list(later.worksheets[j].values)
        assert area in later.sheetnames[j]
        for rate,start,col in [('D01d',274,2),('D02d',291,3)]:
            assert rate in earlier[start-1][0].replace(' ','') and rate==t[4][col]
            for i,limit in enumerate(['3x10/1x25','3x16','3x20','3x25','3x32','3x40','3x50','3x63']):
                out.append([2026,area,rate,limit,earlier[start+3+i][j+1],earlier[start+15][j+1]])
                out.append([2027,area,rate,limit,t[10+i][col],t[6][col]])
    save('power-distribution','year area tariff breaker_upper_a czk_month czk_mwh',out)

if __name__=='__main__':
    eurostat()
    singapore()
    netherlands()
    czech()
    tariffs()
