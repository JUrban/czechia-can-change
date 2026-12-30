"""Extract declared flood activity periods from annex 7.4 of the September 2024 review."""
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_right
from datetime import datetime
import csv,re
from power import save

def pages():
    import pymupdf
    doc=pymupdf.open('.cache/F24')
    for pg in range(578,589):
        page=doc[pg-1]
        # Intersect the horizontal ruling with each column separately. Merged cells
        # can span several declarations and contain text on more than one line.
        edges=[70,132,211,297,366,430,490,524]
        rules=[d['rect'] for d in page.get_drawings() if d['rect'].height<1.6 and d['rect'].width>15]
        words=page.get_text('words')
        columns=[]
        for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
            mid=(lo+hi)/2
            yy=sorted((r.y0+r.y1)/2 for r in rules if r.x0<mid<r.x1)
            breaks=[]
            for y in yy:
                if not breaks or y-breaks[-1]>2:breaks.append(y)
                else:breaks[-1]=max(breaks[-1],y)
            letters=[((y+v)/2,x,w) for x,y,u,v,w,*_ in words if lo<=(x+u)/2<hi]
            bins=defaultdict(list)
            for y,x,w in sorted(letters,key=lambda t:(round(t[0]/3),t[1])):
                bins[bisect_right(breaks,y)-1].append(w)
            columns.append((breaks,bins))
        lines=columns[-1][0]
        for j,(t,b) in enumerate(zip(lines,lines[1:])):
            data=[' '.join(bins[bisect_right(y,(t+b)/2)-1]) for y,bins in columns]
            # Three strings cross the boundary because there is no intervening space.
            if pg==584 and j in (4,5):
                assert data[4].startswith("voda1")
                data[3]+=" voda"
                data[4]=data[4][4:]
            if pg==586 and j==10:
                assert data[3]=="ProstLipkovský potok"
                data[2]+=" Prost"
                data[3]=data[3][5:]
            yield [pg,j,*data]

def time(s):
    if not re.fullmatch(r'\d{1,2}\.0?9\.2024 \d{1,2}:\d\d',s):return None
    return datetime.strptime(s,'%d.%m.%Y %H:%M')

def declarations():
    data=[]
    for pg,j,reg,orp,place,water,start,end,level in pages():
        if not level.startswith('II'):continue
        assert reg and orp and place and water
        codes={'II.':2,'III.':3,'III. Extrém':3,'III.extrém':3}
        scope='region' if place=='celý kraj' else ('repeated' if 'PK Kraje' in place+water else 'district' if 'ORP' in place else 'local')
        t,u=time(start),time(end)
        status='missing time' if ' ' not in end else 'month' if '.06.' in start else 'year' if None in (t,u) else 'order' if t>=u else 'complete'
        minutes=int((u-t).total_seconds()//60) if status=='complete' else ''
        data.append([pg,j,reg,orp,place,water,scope,level,codes[level],int('**' in water),start,end,status,minutes])
    assert len(data)==626
    save('flood-declarations','page line region orp location water scope printed_spa stage water_unspecified declared withdrawn timing minutes',data)
    counts=[]
    for region in list(dict.fromkeys(r[2] for r in data))+['all']:
        g=[r for r in data if r[2]==region or region=='all']
        counts.append([region,len(g),sum(r[8]==2 for r in g),sum(r[8]==3 for r in g),sum('extr' in r[7].lower() for r in g),sum(r[9] for r in g),*[sum(r[6]==s for r in g) for s in ('local','district','region','repeated')],*[sum(r[-2]==s for r in g) for s in ('complete','missing time','year','month','order')]])
    save('flood-coverage','region lines stage2 stage3 including_extreme unspecified_water local district regionwide repeated timed missing_time year_issue month_issue order_issue',counts)
    print(counts[-1])
    for scope in ('all','local'):
        g=[r for r in data if scope=='all' or r[6]==scope]
        for stage in (2,3):
            m=sorted(r[-1] for r in g if r[8]==stage and r[-1])
            print(scope,stage,len(m),m[0],m[(len(m)-1)//2],m[len(m)//2],m[-1])
    checks=[r for r in data if r[-2]!='complete']
    save('kontrola-spa','strana radek kraj orp uzemi tok stupen vyhlaseni odvolani duvod zaznam_povodnove_knihy dolozene_vyhlaseni dolozene_odvolani opravil_dne',[[*r[:6],r[7],r[10],r[11],'čas odvolání' if r[-2]=='missing time' else 'měsíc' if r[-2]=='month' else 'rok','','','',''] for r in checks])

def peaks():
    import pymupdf
    doc=pymupdf.open('.cache/F24')
    data=[]
    for pg in range(54,62):
        table,=doc[pg-1].find_tables().tables
        for line,row in enumerate(table.extract()[1:],1):
            values=[' '.join(v.split()) for v in row]
            assert re.fullmatch(r'\d{6}',values[0])
            data.append([pg,line,*values])
    save('flood-peaks','page line station water profile area_km2 peak_cet level_cm flow_m3_s recurrence_years reached_spa',data)
    print(len(data),len(set(r[2] for r in data)),Counter(r[-1] for r in data))
    return data

def comparisons(data):
    group=defaultdict(list)
    for r in data:group[r[3],r[4]].append(r)
    paired=[]
    with open('evidence/flood-declarations.csv') as f:
        for r in csv.DictReader(f):
            gs=group.get((r['water'],r['location']),[])
            if r['scope']!='local' or len(gs)!=1:continue
            g,=gs
            t=time(r['declared'])
            p=time(g[6])
            delta=int((p-t).total_seconds()//60) if t and p else ''
            paired.append([r['page'],r['line'],r['orp'],r['location'],r['water'],r['printed_spa'],r['declared'],g[0],g[2],g[-1],g[6],delta,delta+60 if delta!='' else ''])
    save('flood-pairs','annex_page line orp location water declared_spa declared_time peak_page station reached_spa peak_cet if_declared_cet_min if_declared_cest_min',paired)
    print(len(paired),Counter(r[5] for r in paired))
    third=[r for r in paired if r[5].startswith('III')]
    print(len(third),len(set(r[8] for r in third)),Counter(r[9] for r in third))
    for r in third:
        if r[-1]=='' or r[-2]<180:print(r)

if __name__=='__main__':
    declarations()
    comparisons(peaks())
