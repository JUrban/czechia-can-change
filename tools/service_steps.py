"""Read the public service step labels. No employee names or individual records."""
from pathlib import Path
import re, warnings
from collections import Counter
import openpyxl
from digital import save
warnings.filterwarnings('ignore',message='Workbook contains no default style')
sources=['DG115B','DG115','DG117B','DG117']
fields='source agenda version service origin action row actor phase suitable digital current_channels planned_channels planned_from'
def actions(k):
    w=openpyxl.load_workbook((Path('.cache')/k).open('rb'),read_only=True,data_only=True)
    t=w['SLUŽBY VS']
    t.reset_dimensions()  # The published XML dimension is A1.
    labels={'Typ služby:':'origin','Identifikátor úkonu:':'action','Vykonavatel úkonu:':'actor',
            'Fáze úkonu:':'phase','Úkon je vhodný pro digitalizaci:':'suitable','Je digitální:':'digital'}
    values={'source':k}
    mode=None
    def output():
        if 'action' not in values:return
        for field in ['current_channels','planned_channels']:
            values[field]=' | '.join(values[field])
        yield [values[f] for f in fields.split()]
        for f in fields.split()[5:]:del values[f]
    for i,r in enumerate(t.values,1):
        a=str(r[0] or '').strip() if r else ''
        if i==6:values['agenda']=r[5]
        if i==12:values['version']=r[5].date().isoformat()
        m=re.match('Služba (S[0-9]+) -',a)
        if m or re.match(r'U[0-9]+ -',a):
            yield from output()
            if m:values['service']=m[1]
            mode=None
        if not a and 'phase' in values and len(r)>8 and r[8] in ('koncová','prostřední','začáteční'):
            values['phase']+=' | '+r[8]
        if a in labels:
            values[labels[a]]=r[8].strip()
            if a=='Identifikátor úkonu:':values['row']=i
        elif a in ('Realizované obslužné kanály','Plánované obslužné kanály'):
            mode='current_channels' if a.startswith('Realizované') else 'planned_channels'
            values[mode]=[]
        elif mode and a and a not in ['Typ','Typ kanálu','Žádná data nejsou k dispozici']:
            values[mode].append(a)
            if mode=='planned_channels':values['planned_from']=str(r[18] or '')
        if a=='Plánované obslužné kanály':values['planned_from']=''
    yield from output()
    w.close()
if __name__=='__main__':
    data=[r for k in sources for r in actions(k)]
    save('service-steps',fields,data)
    for k in sources:
        d=[r for r in data if r[0]==k]
        print(k,d[0][2],len(d),len(set(r[3] for r in d)),Counter(tuple(r[9:11]) for r in d))
        print(Counter(r[12] for r in d).most_common(4))
        for r in d:
            if r[9]!=r[10]:print(r[3:6],r[11:13])
