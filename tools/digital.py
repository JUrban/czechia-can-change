"""Reproduce the digital inclusion tables from the reviewed data. No network calls."""
import csv, io, json, re, zipfile
from pathlib import Path
from lxml import html
import openpyxl

raw=Path('.cache')
out=Path('evidence')

def save(name,fields,rows):
    with (out/(name+'.csv')).open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(rows)

def eurostat():
    countries=['CZ','NL']
    people='IND_TOTAL Y25_34 Y55_64 Y65_74 IND_DEG1 IND_DEG2 IND_DEG3 HHI_Q1 HHI_Q4'.split()
    spec={
        'DGST0':'I_IUGOV1 I_IGOVANYS I_IGOV12IF2 I_IGOVAPR I_IGOVPOST I_IGOVODC I_IGOVBE I_IGOVRCC',
        'DGST1':'I_IRGOVLS I_IRGOVNN I_IRGOVOP I_IRGOVNAP I_IRGOVNNX',
        'DGST2':'HH_ACCESS',
        'DGST3':'I_IU3',
        'DGST5':'I_DSK2_BAB',
    }
    cells=[]
    for src,inds in spec.items():
        data=json.loads((raw/src).read_text())
        hh=src=='DGST2'
        unit='PC_HH' if hh else 'PC_IND'
        typ='hhtyp' if hh else 'ind_type'
        groups=['TOTAL','HH_DEG1','HH_DEG2','HH_DEG3','HHI_Q1','HHI_Q4'] if hh else people
        axes={d:x['category']['index'] for d,x in data['dimension'].items()}
        for ind in inds.split():
            for group in groups:
                if group not in axes[typ]:continue
                for geo in countries:
                    for year in axes['time']:
                        if int(year)<2022:continue
                        labels=dict(geo=geo,time=year,unit=unit,freq='A',indic_is=ind)
                        labels[typ]=group
                        pos=0
                        for dim in data['id']:
                            pos=pos*len(axes[dim])+axes[dim][labels[dim]]
                        val=data['value'].get(str(pos))
                        if val is None:continue
                        cells.append((src,ind,unit,group,geo,year,val,data.get('status',{}).get(str(pos),'')))
    save('digital-eu','source indicator unit group country year pct flag',cells)

def households():
    def book(data):
        return openpyxl.load_workbook(io.BytesIO(data),read_only=True,data_only=True)
    with zipfile.ZipFile(raw/'DGSCIX') as z:
        w=book(z.read('0620042601t.xlsx'))
        g=book(z.read('0620042613t.xlsx'))
    t=list(w['1.6'].values)
    assert t[5]==t[23] and t[5][8]==2025
    regs=[]
    for i in range(6,21):
        assert t[i][0]==t[i+18][0]
        for j in range(1,9):
            regs.append((t[i][0].strip(),t[5][j],round(t[i][j],4),round(t[i+18][j],4)))
    save('digital-regions','kraj centre_year computer_pct internet_pct',regs)
    t=list(w['1.1,2'].values)
    assert 'telefonu' in t[3][5]
    save('digital-households','row group computer_pct internet_thousands internet_pct phone_only_thousands phone_only_pct phone_only_pct_of_connected',
         [(i,t[i-1][0].strip(),*(round(x,4) for x in t[i-1][2:8])) for i in [6,8,9,10,11,12,13,14,16,17,18,19,21,22,23,24,25]])
    t=list(g['13.8,9'].values)
    save('digital-requests','row group official_documents_pct benefit_claim_pct other_request_pct',
         [(i,t[i-1][0].strip(),*(round(t[i-1][j],4) for j in [2,5,8])) for i in [6,8,9,*range(11,18)]])
    t=list(book((raw/'DGIMDA').read_bytes())['HH-IND Data Tables'].values)
    sg=[]
    for i in [9,10,11,27,28,29,30,39,40,41,42,48]:
        tag='internet_household' if i<=11 else 'smartphone' if i<=30 else 'internet_3m' if i<=42 else 'government_activity'
        for j,y in enumerate(t[1]):
            if isinstance(y,(int,float)) and 2020<=y<=2025:
                label=next(x for x in t[i-1] if isinstance(x,str))
                sg.append((i,tag,label.strip(),y,round(100*t[i-1][j],2)))
    save('digital-sg','row measure group year pct',sg)

def fixed():
    with (raw/'DGACC').open() as stream:
        rows=list(csv.reader(stream))
    data=[]
    for j in range(3,len(rows[0])):
        x=[int(r[j]) if r[j].isdigit() else None for r in rows[1:9]]
        if any(v is None for v in x):continue
        assert x[0]==x[1]+x[2]
        data.append((rows[0][j],*x,sum([x[0],*x[3:]])))
    save('fixed-retail','year xdsl adsl vdsl cable ftth_b wll fixed_lte5g other total',data)
    page=(raw/'DGENL.txt').read_text().split('\f')[8]
    table=[]
    for line in page.splitlines():
        p=re.findall(r'(\d+\.\d+)%',line)
        if len(p)==6:table.append([' '.join(line.split(p[0]+'%')[0].split()),*p])
    assert len(table)==13
    save('coverage-nl',(out/'coverage-cz.csv').read_text().splitlines()[0].replace(',',' '),table)

def imda(key):
    # Extract the public article and tables from the page's length-prefixed HTML.
    payload=[]
    for t in html.fromstring((raw/key).read_bytes()).xpath('//script/text()'):
        if t.startswith('self.__next_f.push('):
            block=json.loads(t[len('self.__next_f.push('):-1])
            if len(block)>1 and isinstance(block[1],str):payload.append(block[1])
    s=''.join(payload).encode()
    for match in re.finditer(rb'\n[0-9a-f]+:T([0-9a-f]+),',s):
        part=s[match.end():match.end()+int(match[1],16)].decode()
        if part.startswith('<'):
            yield html.fragment_fromstring(part,create_parent='div')

if __name__=='__main__':
    eurostat()
    households()
    fixed()
