"""Stage the annual waste series with flags intact for review before publication."""
from pathlib import Path
from decimal import Decimal as D
from itertools import product
from math import prod
import csv, json, hashlib

cache=Path('.cache')
target=Path('research/materials')

def inputs():
    out=[]
    for f in ['MAEU','MAEUP','MAEUPR','MAEUC','MAS2','MANEA','MANED','MAEUN','MAEZ','MAEN','MANB','MANS']:
        m=json.loads((cache/(f+'.meta')).read_text())
        assert m['sha256']==hashlib.sha256((cache/f).read_bytes()).hexdigest()
        out.append([f,m['date'],m['url'],m['sha256']])
    return out

def load(key):return json.loads((cache/key).read_text(),parse_float=D)
def save(file,header,rows):
    with (target/(file+'.csv')).open('w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def eurostat():
    rows=[];flags={}
    for key in ['MAEU','MAEUP','MAEUPR','MAEUC']:
        d=load(key)
        assert set(d['id'])<=set('freq waste wst_oper unit geo time'.split())
        axes=[]
        for i,n in zip(d['id'],d['size'],strict=True):
            lookup=d['dimension'][i]['category']['index']
            assert sorted(lookup.values())==list(range(n))
            axes.append(sorted(lookup,key=lookup.get))
        assert axes[0]==['A']
        for k,t in d['extension']['status']['label'].items():
            assert flags.setdefault(k,t)==t
        for offset,labels in enumerate(product(*axes)):
            a=dict(zip(d['id'],labels))
            status=d['status'].get(str(offset),'')
            value=d['value'].get(str(offset),'')
            if status: assert status in flags
            if value=='' and status=='': continue
            rows.append([key,d['extension']['id'],d['updated'],a['geo'],a['time'],a.get('waste',''),a.get('wst_oper',''),a['unit'],value,status,offset])
        assert offset+1==prod(d['size'])
    assert len(rows)==7044 and sum(r[8]!='' for r in rows)==5833
    return rows,sorted(flags.items())

def singapore():
    d=load('MAS2')['Data']
    out=[]
    for r in d['row']:
        for c in r['columns']:
            assert c['value'].isdigit()
            out.append(['MAS2',d['id'],d['dataLastUpdated'],r['seriesNo'],r['rowText'],c['key'],r['uoM'],c['value']])
    assert len(out)==1556
    return out

def verify(eu,sg):
    ix={(k,g,y,w,o,u):D(v) for k,_,_,g,y,w,o,u,v,s,i in eu if v!=''}
    assert len(ix)==5833
    for g in ['CZ','NL']:
        for y in range(2018,2025):
            def op(a):return ix['MAEU',g,str(y),'',a,'THS_T']
            assert abs(op('RCY')-op('RCY_M')-op('RCY_C_D'))<=1
            rate=ix['MAEUC',g,str(y),'','RCY','PC']
            assert abs(rate-100*op('RCY')/op('GEN'))<D('.08'),(g,y,rate)
    for (k,g,y,w,o,u),v in ix.items():
        if k=='MAEUPR': assert ix['MAEUP',g,y,w,'RCY',u]==v
    data={(n,y):int(v) for _,_,_,n,_,y,_,v in sg}
    assert len(data)==1556 and ('4.14','2025') not in data
    for y in ['2024','2025']:
        def stream(i):return data[str(i),y]
        assert stream(1)==stream(2)+stream(3)
        print(y,stream(4),round(100*(stream(2)-stream('2.1'))/(stream(1)-stream('1.1')),2))

if __name__=='__main__':
    eu,flags=eurostat()
    sg=singapore()
    verify(eu,sg)
    save('reviewed','key retrieved url sha256',inputs())
    save('eu','key dataset updated country year waste operation unit value flag offset',eu)
    save('flags','flag meaning',flags)
    save('sg','key dataset updated series label year unit value',sg)
