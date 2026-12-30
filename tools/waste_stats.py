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
def food():
    import json,itertools
    data=json.loads((raw/'MAEF').read_bytes(),parse_float=D)
    assert data['id']==['freq','wst_oper','waste','nace_r2','unit','geo','time']
    axes=[d[x]['category']['index'] for d in [data['dimension']] for x in data['id']]
    values=[]
    for i,(_,_,_,sector,unit,geo,year) in enumerate(itertools.product(*(sorted(d,key=d.get) for d in axes))):
        values.append([geo,year,sector,unit,data['value'][str(i)],data['status'].get(str(i),''),i])
    save('waste-food','country year sector unit value flag offset',values)

def deposits():
    # MAMML p. 20. Manually transcribed because the slide uses an embedded image.
    rows=[
        ['Praha',55327078,1309000,42],['Brno',14867583,379000,39],['Ostrava',11304338,289000,39],
        ['Olomouc',4281819,100408,43],['Most',2520217,66401,38],['Karviná',1888991,53209,36],
        ['Svitavy',700324,16800,42],['Bučovice',235747,6464,36],['Semily',316092,8470,37],
        ['Valašské Klobouky',178477,4946,36],['Pacov',177749,4717,38],['Velké Pavlovice',122118,3140,39],
        ['Velký Osek',110424,2491,44],['Kunčice pod Ondřejníkem',91755,2373,39],['Otice',43099,1441,30],
        ['Kašava',32781,937,35],['Pašovice',23113,710,33],['Vysočina',21430,700,31],['Kvilda',9918,139,71]]
    save('waste-deposits','town scenario_czk people printed_czk_person recomputed',[
        [*r,round(D(r[1])/r[2],4)] for r in rows])

if __name__=='__main__':
    food()
    deposits()
def exposure():
    # A scenario only. The 2027 study population list is a proxy for scale.
    pop=[int(r['people']) for r in read('waste-municipalities')]
    save('waste-access','lower upper towns residents',[
        [lo,hi or '',sum(1 for n in pop if lo<=n and (not hi or n<=hi)),sum(n for n in pop if lo<=n and (not hi or n<=hi))]
        for lo,hi in [(1,250),(251,299),(300,300),(301,350),(351,None)]])
    # Infer a constant volume from the explanatory memorandum. No assumption on legal eligibility.
    units=2500000000
    cases=[]
    for price in (3,4,5):
        for rate in [80,85,87,90,95,98]:
            unclaimed=units*price*(100-rate)//100
            cases.append([units,price,rate,unclaimed,unclaimed*15//100])
    save('waste-cash','annual_units deposit_czk paid_back_pct unclaimed_czk gross_town_share_before_adjustments',cases)

if __name__=='__main__':exposure()
