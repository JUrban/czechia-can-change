"""First comparison of Czech provision, Dutch waiting status and Singapore capacity."""
from pathlib import Path
from collections import Counter
import csv, json, hashlib, sys, re
from lxml import html
from openpyxl import load_workbook

out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('research/longcare')
out.mkdir(exist_ok=True,parents=True)

def write(name,headers,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([headers.split(),*rows])

def tables(k):
    doc=html.fromstring(Path('.cache',k).read_text())
    for sup in doc.xpath('//table//sup'):
        sup.drop_tree()
    return [[[' '.join(c.text_content().split()) for c in r.xpath('./td|./th')] for r in t.xpath('.//tr')] for t in doc.xpath('//table')]

cz=tables('LTMZI')
czrows=[]
for i,unit in enumerate(['facilities_dec31','beds_dec31','residents_dec31','annual_service_clients']):
    table=cz[i]
    assert list(map(int,table[0][1:]))==list(range(2018,2026))
    for label,*cells in table[1:]:
        assert len(cells)==8
        czrows.extend((year,unit,label,int(n.replace(' ',''))) for year,n in zip(table[0][1:],cells))
assert len(czrows)==176
write('czech','year measure service count',czrows)

sg=tables('LTSG11')
sgrows=[]
for i,n,names in ((1,4,['nursing','public','nonprofit','private']),(2,2,['day','home'])):
    assert sg[i][0][1:]==['2023','2024','2025']
    for label,(text,*values) in zip(names,sg[i][1:n+1],strict=True):
        assert len(values)==3
        for year,v in enumerate(values,2023):
            assert re.fullmatch(r'\d{1,2},\d{3}',v),v
            sgrows.append((year,'beds' if i==1 else 'places',label,int(v.replace(',',''))))
for year in range(2023,2026):
    n,*parts=[v for y,u,k,v in sgrows if y==year and u=='beds']
    assert n==sum(parts)
# The workbook embeds the superscript marker at the end of the day-place cell.
with open('.cache/LTSGX','rb') as f:
    book=list(load_workbook(f,read_only=True,data_only=True).active.values)
assert book[2][23:26]==(2023,2024,2025)
idx=dict(nursing=25,public=26,nonprofit=27,private=28,day=45,home=47)
for y,unit,k,value in sgrows:
    cell=book[idx[k]-1][y-2000]
    if (k,y)==('day',2024):
        assert cell=='9,1009' and value==9100
    else:
        assert cell==value,(y,k,cell)
write('singapore','year unit category number',sgrows)

counts=Counter()
records=0
with open('.cache/LTNL1','rb') as f:
    s=load_workbook(f,read_only=True,data_only=True).active
    s.reset_dimensions()
    it=s.values
    header=next(it)
    assert header[7:]==('met_zonder_wlz_zorg','code_wachtsoort','wachtsoort_naam','code_wachttijd_periode','code_sector','peildatum','N_clienten')
    for r in it:
        if not any(r): continue
        records+=1
        status=r[8]
        assert r[9]=={'ap':'actief plaatsen','up':'urgent plaatsen','wov':'wacht op voorkeur'}[status],r[9]
        assert r[7] in ('met Wlz-zorg','zonder Wlz-zorg')
        assert r[11] in ('VenV','GGZ','GHZ') and r[13]>0
        counts[r[12].date().isoformat(),r[11],status]+=r[13]
        counts[r[12].date().isoformat(),r[11],status,r[7]]+=r[13]
assert records==81360
nlrows=[]
for k in sorted(counts):
    if len(k)==3:
        a,b=[counts[k+(s,)] for s in ('met Wlz-zorg','zonder Wlz-zorg')]
        assert a+b==counts[k]
        nlrows.append((*k,a,b,a+b))
assert len(nlrows)==54
assert [sum(r[-1] for r in nlrows if r[0]==f'2026-{m:02d}-01') for m in range(6,12)]==[19772,20352,20775,20976,21327,21286]
write('dutch','date sector status with_wlz without_wlz total',nlrows)

# A089 reports home healthcare. Its annual counts cannot be combined with social-care use.
with open('.cache/LTDB1','rb') as f:
    book=load_workbook(f,read_only=True,data_only=True)
    national,regional=[list(book.worksheets[t].iter_rows(max_row=23,values_only=True)) for t in (1,3)]
assert national[8][0]=='Počet návštěv: celkem' and regional[11][0]=='Počet pacientů DZP: celkem'
a089=[]
for tab,n in [(national,19),(regional,14)]:
    for j in range(1,n+1):
        printed=tab[6][j]
        yr=int(str(printed)[:4]) if tab is national else 2025
        if tab is national:assert yr==2006+j
        counts=[tab[i-1][j] for i in [9,10,12,13,14,15,16,17]]
        assert abs(sum(counts[3:6])-counts[2])<1e-6 and abs(sum(counts[6:])-counts[2])<1e-6
        # Drop binary noise, retain the fractional estimates in 2014.
        assert all(v is None or abs(v*2-round(v*2))<1e-6 for v in counts)
        counts=[None if v is None else round(v) if abs(v-round(v))<1e-6 else v for v in counts]
        a089.append([yr,printed,'CZ' if tab is national else printed,*counts])
for j in range(3,11):
    assert sum(row[j] for row in a089[19:])==a089[18][j]
write('home-health','year printed_heading provider_area visits procedures patients age0_19 age20_64 age65_plus men women',a089)

def inputs():
    for k in 'LTNZ1811 LTDB1 LTDB2 LTNZ290 LTA25290 LTPR10 LTP7S LTMZI LTMZM LTMZP LTHOSP LTSOC LTPAR LTPH125 LTPNP LTNK24 LTNL LTNLWAIT LTNL1 LTNL2 LTSG11 LTSGX LTSG4 LTSG7 LTSG8 LTSG9'.split():
        d=json.loads(Path('.cache',k+'.meta').read_text())
        assert d['sha256']==hashlib.sha256(Path('.cache',k).read_bytes()).hexdigest()
        yield k,d['url'],d['date'],d['sha256']
write('reviewed','key url retrieved sha256',inputs())
print('Social care, waiting, capacity and home healthcare rows',len(czrows),len(nlrows),len(sgrows),len(a089))
