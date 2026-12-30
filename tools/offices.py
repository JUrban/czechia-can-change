"""Cadastral workloads, never performance ranks. January through September, matched by published labels."""
from pathlib import Path
import csv, io, zipfile
from openpyxl import load_workbook
from itertools import product
from decimal import Decimal as D

fields="proceedings ownership lien_added lien_removed easement_added easement_removed preemption building repurchase prohibition trust lease subpledge".split()

def save(name,header,rows):
    with open('evidence/office-'+name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

def cumulatives():
    cache=Path('.cache')
    with zipfile.ZipFile(cache/'OFCUY') as z:
        for year,q in product((2025,2026),(1,2,3)):
            key='OFCUY' if year==2025 else {1:'OFCUQ1',2:'OFCUQ2',3:'OFCUQ'}[q]
            data=z.read('statistiky-2025-'+'123'[:q]+'Q-V.xlsx') if year==2025 else (cache/key).read_bytes()
            ws=load_workbook(io.BytesIO(data),read_only=True,data_only=True).active
            a=list(ws.values)
            assert 'Počet řízení'==a[1][2] and str(year) in str(a[-1][0])
            assert '30.09.' in a[-1][0] if q==3 else ('30.06.' if q==2 else '31.03.') in a[-1][0]
            offices=[(i,r) for i,r in enumerate(a,1) if r[1] and type(r[2])==int]
            for i in range(len(fields)):
                assert sum(r[2+i] or 0 for j,r in offices)==a[18][2+i]
            for i,r in offices:
                yield [year,q,key,i,r[0],r[1],*[x or 0 for x in r[2:15]]]

def rates(rows):
    # Provisional area crosswalk. Retain the original site labels separately.
    by={}
    for year,q,_,_,region,site,*counts in rows:
        unit='Žďár + Velké Meziříčí' if site in ('Žďár nad Sázavou','Velké Meziříčí') else site
        slot=year,q,region,unit
        by[slot]=[x+y for x,y in zip(by.get(slot,[0]*len(fields)),counts)]
    assert len(by)==6*93
    for (year,q,region,unit),x in by.items():
        prev=by.get((year,q-1,region,unit),[0]*len(fields) if q==1 else None)
        assert prev is not None
        cases,owner,added,dropped,*rest=[a-b for a,b in zip(x,prev)]
        yield [year,q,region,unit,cases,owner,added,dropped]

def costs():
    for unit,pay,months,count in [('outside_assessment',750,1,80),('task_design',750,1,80),('mentor_time',750,1,12*40),('analyst_adjustment',6000,12,100),('analyst_adjustment',10000,12,100),('analyst_adjustment',6000,12,1000),('graduate_gross',45000,12,12)]:
        factor=D('1.338') if unit in ('analyst_adjustment','graduate_gross') else D(1)
        yield [unit,pay,months,count,factor,int(pay*months*count*factor)]

def build():
    rows=list(cumulatives())
    save('cumulative','year to_quarter source row authority office'.split()+fields,rows)
    save('increments','year quarter authority office proceedings ownership lien_added lien_removed'.split(),rates(rows))
    save('costs','input unit_czk months units employer_multiplier total_czk'.split(),costs())

if __name__=='__main__':
    build()
