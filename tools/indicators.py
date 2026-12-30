"""Reproduce the WDI vintage and common-year selections from the acquisition cache."""
import csv,json
from pathlib import Path
CODES=['CZE','NLD','SGP']
def write(name,rows):
    with open(Path('evidence')/name,'w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerows(rows)
observations=[['series','country','year','value','observation_status','release','retrieved']]
recent=[['series','indicator','year',*CODES,'release','retrieved','url','sha256']]
for key,url in [s.split() for s in Path('research/reading-list.txt').read_text().splitlines() if s.startswith('W')]:
    metadata=json.loads(Path('.cache',key+'.meta').read_text())
    header,body=json.loads(Path('.cache',key).read_text())
    assert header['pages']==1 and len(body)==header['total']
    indicator=body[0]['indicator']
    values={}
    for item in body:
        year=int(item['date'])
        iso=item['countryiso3code']
        assert iso in CODES and item['indicator']==indicator and (iso,year) not in values
        values[iso,year]=item['value']
        if year>=2000 and item['value'] is not None:
            observations.append([indicator['id'],iso,year,item['value'],item['obs_status'],header['lastupdated'],metadata['date']])
    common=max(y for _,y in values if all(values.get((iso,y)) is not None for iso in CODES))
    recent.append([indicator['id'],indicator['value'],common,*[values[iso,common] for iso in CODES],header['lastupdated'],metadata['date'],url,metadata['sha256']])
write('wdi.csv',observations)
write('common-year.csv',recent)
