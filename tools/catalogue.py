"""Freeze reviewed source pointers. This script is for a new evidence vintage only."""
from pathlib import Path
import csv,json,hashlib
def meta(key):
    item=json.loads(Path('.cache',key+'.meta').read_text())
    assert item['sha256']==hashlib.sha256(Path('.cache',key).read_bytes()).hexdigest()
    return item
with open('evidence/sources.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['id','title','locator','url','retrieved','sha256','fetch_url'])
    for line in Path('research/sources.txt').read_text().splitlines():
        key,title,loc=line.split('|')
        item=meta(key)
        address={'FIT3':'https://doi.org/10.1007/s10620-019-05587-6',
                 'RVT1':'https://doi.org/10.7326/ANNALS-24-01885',
                 'RVT2':'https://doi.org/10.1158/1055-9965.EPI-20-1793',
                 'RVT3':'https://doi.org/10.7326/M17-1361',
                 'CZ30SCI':'https://doi.org/10.1016/j.aap.2026.108547'}.get(key,item['final'])
        out.writerow([key,title,loc,address,item['date'],item['sha256'],item['url']])
with open('evidence/raw-inputs.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['id','url','retrieved','sha256'])
    for line in Path('evidence/inputs.txt').read_text().splitlines():
        key,url=line.split()
        item=meta(key)
        out.writerow([key,url,item['date'],item['sha256']])

with open('evidence/reviewed-inputs.txt','w') as f:
    keys=set()
    for name in ['sources','raw-inputs']:
        with open('evidence/'+name+'.csv') as stream:
            for row in csv.DictReader(stream):
                if row['id'] not in keys:
                    print(row['id'],row.get('fetch_url',row['url']),file=f)
                keys.add(row['id'])
