"""Initial evidence for the childcare policy paper. Match the December Eurostat release by code."""
from decimal import Decimal as D
import csv, json, hashlib
from pathlib import Path
out=Path('research/care')
raw=Path('.cache')
def tab(name,names,data):
    with (out/(name+'.csv')).open('w') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(names.split())
        w.writerows(data)

def check():
    inputs=[]
    for k in ('KIEU','KICZL','KICZED','KICZOA','KICZMD','KICZDN','KINL26','KINL27','KINLP','KISGICD','KISGP','RVRPT','TXNLEN'):
        m=json.loads((raw/(k+'.meta')).read_text())
        assert m['sha256']==hashlib.sha256((raw/k).read_bytes()).hexdigest()
        inputs.append([k,m['date'],m['url'],m['sha256']])
    manifest=out/'first-inputs.csv'
    if manifest.exists():
        with manifest.open() as stream: assert list(csv.reader(stream))[1:]==inputs
    else: tab('first-inputs','id date url sha256',inputs)
    s=json.loads((raw/'KIEU').read_text(),parse_float=D)
    assert s['label'].startswith('Children in formal childcare or education')
    assert s['updated'].startswith('2026-12-16')
    def item(**codes):
        assert set(codes)==set(s['id'])
        key=0
        for dim,size in zip(s['id'],s['size'],strict=True):
            key=key*size+s['dimension'][dim]['category']['index'][codes[dim]]
        assert not s.get('status',{}).get(str(key))
        return D(s['value'][str(key)])
    rows=[]
    for age in ['Y_LT3','Y3-CSA']:
        for geo in ['CZ','NL','EU27_2020']:
            for year in range(2014,2026):
                a,b,c=[item(freq='A',unit='PC',duration=h,geo=geo,age=age,time=str(year))
                       for h in ('H0','H1-29','H_GE30')]
                assert abs(a+b+c-100)<=D('0.1')
                rows.append([geo,year,age,a,b,c,b+c])
    tab('formal','geo year age zero_pct one_to_29_pct thirty_plus_pct any_sum_pct',rows)
    assert [r[-1] for r in rows if r[1]==2025 and r[2]=='Y_LT3']==list(map(D,['7.9','66.5','40.5']))
    print('Verified',len(rows),'groups and',len(inputs),'inputs.')
if __name__=='__main__':check()
