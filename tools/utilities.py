"""Reproduce the two Czech benchmarking files in each of two years. No entity names."""
from collections import Counter,defaultdict
import re
from power import sheet,save
keys=['WAVP','WAV','WAKP','WAK']
fields='source year service row comparison region owner_band model people assets_k network_k plant_k minimum_k model_k short_k short_per_m3 billed_m price limit theoretical printed_diff printed_over charge_m other_m formed_m used_m input_k unbilled_k lost_k km renewed_km since_2020_km'
def fmt(x):
    return round(x,8) if isinstance(x,float) else x
def collect(key):
    b=sheet(key)
    g=b.worksheets[0].iter_rows(min_row=4,values_only=True)
    head={str(v).strip():j for j,v in enumerate(next(g))}
    c=key[2]
    w=c=='V'
    year=2023 if key.endswith('P') else 2024
    s='water' if w else 'sewer'
    z='Z'+c+'C'
    n,profit,vol,price,formed=(43,57,'ZVC53',30,62) if w else (47,62,'KV00',34,67)
    out=[]; links={}; checks=[]; flagged=[]; excluded=[]
    for j,r in enumerate(g,5):
        if str(r[12]).strip():
            excluded.append([key,j,r[0]])
            continue
        def v(code):return r[head[code]]
        def cc(i):return v(z+str(i))
        def om(i):return v(c+'OM'+i)
        model,=[m for m in (1,2,3) if isinstance(om('08.'+str(m)),(int,float))]
        assert model=={'Oddílný':1,'Smíšený':2,'Oddílný servisní smlouva':2,'Kombinovaný':3}[r[8]]
        net,plant=(v('ZV28'),v('ZVU29')) if w else (v('ZK32'),v('ZKč33'))
        minimum=net/(80 if w else 90)+plant/(45 if w else 40)
        base=sum(cc(n+i) for i in {1:(1,2),2:(0,1),3:(0,1,2)}[model])
        add=min(cc(profit),cc(profit+2))
        funding=1000*max(0,base+(max(0,add) if model==1 else add))
        gap=max(0,minimum-funding)
        theory=(cc(n+7)+max(0,minimum/1000-base))/v(vol)
        for actual,calc in [(om('00'),net+plant),(om('07'),minimum),(om('08.'+str(model)),funding),(om('10'),gap),(om('11'),gap/(1000*v(vol))),(v(c+'E'+str(model+8).zfill(2)),theory)]:
            assert abs(actual-calc)<1e-6,(key,j,actual,calc)
        limit=v('SÚC')
        diff,flag=r[head['SÚC']+1:head['SÚC']+3]
        assert flag in ('ANO','NE')
        if abs(theory-limit-diff)>1e-6 or (flag=='ANO')!=(theory>limit):
            checks.append([key,j,r[0],fmt(limit),fmt(theory),fmt(diff),flag,'ANO' if theory>limit else 'NE','',''])
        if cc(formed)*1000>om('00') or cc(formed)<0:
            flagged.append([key,j,r[0],fmt(om('00')/1000),fmt(om('07')/1000),cc(formed),cc(formed+1),'',''])
        code=tuple(sorted(r[11].split(';')))
        assert all(re.fullmatch(r'\d{4}-\d{6}-\d{8}-\d/\d+-\d{8}',x) for x in code)
        links[j]=code
        region=r[7].strip(';')
        losses=[v('ZV'+i) for i in ('09','12','13')] if w else ['']*3
        km=v('ZV02' if w else 'ZK04')
        length=[om('21')-v('ZV02.2' if w else 'ZK04.2'),om('21')] if year==2024 else ['','']
        line=[key,year,s,j,r[0],region,r[9].split('.')[0],r[8],v('Z'+c+'01'),om('00'),net,plant,minimum,funding,gap,om('11'),v(vol),cc(price),limit,theory,diff,flag,cc(formed+2),cc(formed+3),cc(formed),cc(formed+1),*losses,km,*length]
        assert len(line)==len(fields.split())
        out.append(list(map(fmt,line)))
    b.close()
    print(key,len(out),len(checks),len(flagged),flush=True)
    return out,links,checks,flagged,excluded

def main():
    out=[];links={};checks=[];flagged=[];excluded=[]
    for k in keys:
        d,m,c,f,e=collect(k)
        out+=d;links[k]=m;checks+=c;flagged+=f;excluded+=e
    save('water-returns',fields,out)
    save('water-exclusions','source excel_row comparison',excluded)
    save('kontrola-cen','zdroj radek cislo_porovnani mez_kc_m3 teoreticka_kc_m3 rozdil_v_tabulce prekroceni_v_tabulce prekroceni_podle_ceny overeno_dne vysvetleni',checks)
    save('kontrola-obnovy','zdroj radek cislo_porovnani majetek_mil_kc minimum_mil_kc tvorba_mil_kc cerpani_mil_kc overeno_dne vysvetleni',flagged)
    pairs=[]
    for k in ('WAV','WAK'):
        def index(key):
            groups=defaultdict(list)
            for row,code in links[key].items(): groups[code].append(row)
            return {g:rs[0] for g,rs in groups.items() if len(rs)==1 and len(g)==len(set(g))}
        prev,current=index(k+'P'),index(k)
        freq=[Counter(x for code in links[a].values() for x in code) for a in (k+'P',k)]
        for g,j in current.items():
            if g in prev:
                pairs.append([k+'P',prev[g],k,j,len(g),int(all(z[x]==1 for z in freq for x in g))])
    save('water-pairs','source_before row_before source_after row_after n_records no_overlap',pairs)
if __name__=='__main__': main()
