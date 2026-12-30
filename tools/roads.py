"""Reconcile crash data. Use --raw for the archived extracts and no flag for derived tables."""
from decimal import Decimal as D
from pathlib import Path
import csv, json, itertools, re, sys
from lxml import html

root=Path('evidence')
cache=Path('.cache')
def read(name):
    with open(root/(name+'.csv')) as f:return list(csv.DictReader(f))

def write(name,cols,records):
    with open(root/(name+'.csv'),'w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(cols.split())
        out.writerows(records)

def table(code,num=0):
    t=html.parse(str(cache/code)).xpath('//table')[num]
    return [[' '.join(c.text_content().split()) for c in r.xpath('./td|./th')] for r in t.xpath('.//tr')]

def ints(row):
    return [int(x.replace(' ','')) for x in row]

def czech():
    chapters=['CZREGCR','CZREGIN','CZCORR']
    areas=[table(k) for k in chapters]
    data=[]
    for i in range(1,16):
        name=areas[0][i][0]
        assert all(t[i][0]==name and t[0][1:]==list(map(str,range(2020,2026))) for t in areas)
        for y in range(2020,2026):
            data.append([name,y,*ints([t[i][y-2019] for t in areas])])
    write('road-regions','region year injury_crashes people_injured killed_30d',data)
    loc=[]
    for k,start,measure in [('CZCITY',1,'injury_crashes'),('CZCOR',10,'people_injured'),('CZCOR',1,'killed_30d')]:
        t=table(k)
        assert 'na dálnicích' in t[start+1][0] and 'mimo obce' in t[start+3][0]
        for j,y in enumerate(t[0][1:],1):
            values=ints([t[i][j] for i in range(start,start+4)])
            loc.append([k,y,measure,*values,values[0]-sum(values[1:])])
    write('road-locations','source year measure total motorway built_up_other outside_other residual',loc)
    for k in ('CZCOR','CZCORR'):
        old=table({'CZCOR':'CZREH','CZCORR':'CZUNT'}[k])
        for before,now in zip(old,table(k),strict=True):
            if len(now)>1:assert ints(before[2:])==ints(now[1:-1]),(k,now,before)

def eu():
    data=[]
    for k in ['EUPERF','EUPLAT','EUSITE','EUPL','EUMODES']:
        a=json.loads((cache/k).read_text())
        codes=[sorted(a['dimension'][d]['category']['index'],key=a['dimension'][d]['category']['index'].get)
               for d in a['id']]
        for i,coords in enumerate(itertools.product(*codes)):
            r=dict(zip(a['id'],coords))
            pos=str(i)
            if int(r['time'])<2019 or pos not in a['value']:continue
            if k=='EUPERF' and (r['mot_nrg']!='TOTAL' or r['vehicle']!='TOTAL'):continue
            if k=='EUPLAT' and r['vehicle']!='TOTAL':continue
            if k=='EUPL' and (r['sex']!='T' or r['unit']!='NR'):continue
            sub={'EUPERF':'regisveh','EUPLAT':'tra_infr','EUSITE':'tra_infr','EUPL':'pers_cat','EUMODES':'vehicle'}[k]
            data.append([k,r['time'],r['geo'],r['unit'],r[sub],r.get('age','TOTAL'),a['value'][pos],a.get('status',{}).get(pos,''),pos])
    write('road-eu','source year geo unit category age value status index',data)

def reported():
    sg=json.loads((cache/'SGCAS').read_text())['Data']['row']
    rate=json.loads((cache/'SGDEATH').read_text())['Data']['row'][0]
    def lookup(r,year):return next(p['value'] for p in r['columns'] if p['key']==str(year))
    assert rate['uoM']=='Per 100,000 Population'
    s=[]
    for year in range(2019,2026):
        for offset,measure in [(0,'killed'),(15,'injured')]:
            values=[int(lookup(r,year)) for r in sg[offset:offset+15]]
            assert values[6]==sum(values[7:9]) and values[9]==sum(values[10:13])
            assert values[0]==sum(values[i] for i in (1,2,3,4,5,6,9,13,14))
            for i,n in enumerate(values):
                s.append([year,measure,sg[i+offset]['rowText'],int(i in (7,8,10,11,12)),n])
    write('road-singapore','year measure category included_in_parent people',s)
    nl={int(r[0]):ints(r[1:]) for r in table('NLR25')[1:] if int(r[0])>=2019}
    write('road-netherlands','year cyclists passenger_car other total',[[y,*values,sum(values)]for y,values in nl.items()])
    official={r[0]:ints(r[1:3]) for r in table('ECFIN') if r[0] in ('Czechia','Netherlands')}
    cz={int(y):n for k in ['CZ19R','CZCOR'] for y,n in zip(table(k)[0][1:],ints(table(k)[1][1:]))}
    alt=Path('.cache/CZCOSTD.txt').read_text()
    assert 'do 24 hodin od nehody bylo v roce 2025 usmrceno 421 osob' in alt
    assert 'do 30 dnů od nehody usmrceno 475 osob' in alt
    reported=[]
    for y in range(2019,2026):
        reported.extend([[y,'CZE','yearbook',cz[y],'','CZ19R' if y==2019 else 'CZCOR'],
                         [y,'NLD','national',sum(nl[y]),'','NLR25'],
                         [y,'SGP','police',lookup(sg[0],y),D(lookup(rate,y))*10,'SGCAS SGDEATH']])
    for c,n in [('CZE','Czechia'),('NLD','Netherlands')]:
        reported.append([2025,c,'CARE',*official[n],'ECFIN'])
    reported.extend([[2025,'CZE','CDV24h',421,'','CZCOSTD'],[2025,'CZE','CDV30d',475,'','CZCOSTD']])
    write('road-reported','year country series deaths published_per_million source',reported)

def derive():
    pop={(r['year'],r['country']):D(r['value']) for r in read('wdi') if r['series']=='SP.POP.TOTL'}
    e={(r['source'],r['year'],r['geo'],r['category']):D(r['value']) for r in read('road-eu') if r['age']=='TOTAL'}
    obs=read('road-reported')
    for y,c in itertools.product(range(2019,2025),('CZE','NLD')):
        total=e['EUSITE',str(y),c[:2],'TOTAL']
        obs.append(dict(year=str(y),country=c,series='CARE',deaths=str(total),source='EUSITE'))
    data=[]
    for r in obs:
        y,c=r['year'],r['country']
        d=D(r['deaths'])
        per=D(10**6)*d/pop[y,c]
        v=e.get(('EUPERF',y,c[:2],'TERNAT_REG'))
        u=e.get(('EUPLAT',y,c[:2],'TOTAL'))
        def measure(x):return round(d*1000/x,4) if x else ''
        data.append([c,y,r['series'],r['source'],d,pop[y,c],round(per,4),v or '',u or '',measure(v),measure(u)])
    write('road-burden','country year series source deaths population per_million territory_m_vkm road_table_m_vkm per_bn_territory per_bn_road_table',sorted(data))
    for row in sorted(data):
        if row[1]>='2024':print(' '.join(map(str,row)))
    for r in read('road-locations'):
        if r['residual']!='0':print('Location difference',r['measure'],r['year'],r['residual'])
    group=[]
    regions=read('road-regions')
    for n in dict.fromkeys(r['region'] for r in regions):
        a=[]
        for start in [2020,2023]:
            rows=[r for r in regions if r['region']==n and start<=int(r['year'])<start+3]
            a.extend(sum(int(r[field]) for r in rows) for field in ['injury_crashes','killed_30d'])
        group.append([n,*a,a[2]-a[0],a[3]-a[1],round(D(a[3])*1000/a[2],2)])
    write('road-review','region crashes_2020_22 deaths_2020_22 crashes_2023_25 deaths_2023_25 delta_crashes delta_deaths later_deaths_per_1000_injury_crashes',group)
if __name__=='__main__':
    if '--raw' in sys.argv:
        czech()
        eu()
        reported()
    derive()
