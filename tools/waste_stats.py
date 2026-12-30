"""Use the staged CBS records and local tariff sheets to test two comparisons."""
from decimal import Decimal as D
from roads import read
from power import save,raw
from pathlib import Path
import csv,re,subprocess

def sensitivity(read):
    cells={}
    for r in read('waste-sorting'):
        if r['numeric']=='1' and D(r['input_t'])>0:
            cells.setdefault(int(r['year']),{})[r['code']]=tuple(D(r[k]) for k in ('input_t','recovered_t','burn_t','difference_t','unknown_fraction_t'))
    keep={}
    for year,g in cells.items():
        keep[year,'all']=set(g)
        keep[year,'within_1t']={k for k,v in g.items() if abs(v[3])<=1}
        keep[year,'named_and_burn']={k for k in keep[year,'within_1t'] if g[k][2]>0 and g[k][4]==0}
    out=[]
    for panel in [0,1]:
        for label in ('all','within_1t','named_and_burn'):
            for year in (2024,2025):
                group=keep[year,label]
                if panel:group=group & keep[4049-year,label]
                a,b,c,d,e=[sum(x) for x in zip(*(cells[year][k] for k in group))]
                out.append([year,panel,label,len(group),a,b,c,d,e,round(100*b/a,5),round(100*(b-e)/a,5)])
    return out

def rates():
    out=[]
    for key in ['MAX26','MAX27']:
        pages=subprocess.check_output(['pdftotext','-layout',raw/key,'-']).decode().split('\f')
        shares=[]
        for item in ['Papír','Plasty','Sklo směsné']:
            part,=re.findall(r'^'+item+r'\s+(\d+,\d+) %',pages[6],re.M)
            shares.append(D(part.replace(',','.')))
        lines=[s.split('obyvatel')[-1] for s in pages[1].splitlines() if 'obyvatel' in s]
        assert len(lines)==6
        for line,low,high in zip(lines,[1,1001,2001,5001,15001,50001],[1000,2000,5000,15000,50000,''],strict=True):
            values=[int(z.replace(' ','')) for z in re.findall(r'\d{1,2} \d{3}',line)]
            assert len(values)==7
            for material,share,price in zip(['paper','plastic','mixed_glass'],shares,values):
                out.append([key,int('20'+key[-2:]),low,high,material,price,share,share*price/100])
    return out

def stage():
    for name in ['eu','sg','flags']:
        with Path('research/materials',name+'.csv').open() as fp:
            r=csv.reader(fp)
            save('waste-'+name,' '.join(next(r)),r)

if __name__=='__main__':
    save('waste-sensitivity','year matched filter municipalities input_t recovered_t burn_t difference_t unknown_t recovered_pct excluding_unknown_pct',sensitivity(read))
    save('waste-rates','source year lower upper material rate share_pct czk_per_t',rates())
    stage()
