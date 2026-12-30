"""Power tables shared by the reader and PDF."""
from decimal import Decimal as D
def tables(rows,f,table):
    def get(n):return rows('power-'+n)
    out={}
    p={(r['source'],r['country'],r['period'],r['band'],r['component']):D(r['per_kwh'])*1000 for r in get('price') if r['currency']=='EUR'}
    def gap(pair):
        a,b=pair
        return [f(a,1),f(b,1),f(a-b,1)]
    for k,tax,bands,name in [('PWU0','I_TAX','KWH_LT1000 KWH1000-2499 KWH2500-4999 KWH5000-14999 KWH_GE15000','kWh'),('PWU1','X_VAT','MWH_LT20 MWH20-499 MWH500-1999 MWH2000-19999 MWH20000-69999 MWH70000-149999','MWh')]:
        lines=[]
        for band in bands.split():
            b=band[3:].replace('_LT','Under ').replace('_GE','At least ').replace('-', '–')
            import re
            lines.append([re.sub('[0-9]+',lambda m:f(m[0],0),b)]+gap([p[k,c,'2026-S1',band,tax] for c in ('CZ','NL')]))
        out['bands'+name]=table(['Annual '+name,'CZ €/MWh','NL €/MWh','CZ less NL'],lines)
    components=[]
    for field in ('NRG_SUP','NETC','TAX_FEE_LEV_CHRG'):
        components.append([p['PWU2',c,'2025','KWH2500-4999',field] for c in ('CZ','NL')])
    components.append(list(map(sum,zip(*components))))
    out['billparts']=table(['2025, €/MWh','Czechia','Netherlands','Difference'],[[k]+gap(r) for k,r in zip(('Energy and supply','Network','All taxes and levies','Sum of components'),components)])
    out['breakers']=table(['Area','D01d, CZK','D02d, CZK','D01d less D02d','Equal at kWh'],[[r['area']]+[f(r[x],2) for x in ('d01d_czk','d02d_czk','difference_czk')]+[f(r['crossing_kwh'],0)] for r in get('home-cases') if (r['year'],r['breaker_upper_a'],r['kwh'])==('2027','3x25','3000')])
    out['offset']=table(['Basis','Before','After','Bill falls','Support falls','Kept'],[[r['route'].title()]+[f(r[k],0)for k in 'before_czk after_czk fall_czk housing_fall retained_czk'.split()]for r in get('offset')])
    vol={(r['country'],r['balance'],r['product']):D(r['gwh']) for r in get('volume') if r['year']=='2025'}
    amounts=[]
    for label,b,code in [('Gross production','GEP','TOTAL'),('Nuclear','GEP','N900H'),('Natural gas','GEP','G3000'),('Wind','GEP','RA300'),('Solar PV','GEP','RA420'),('Imports','IMP','E7000'),('Exports','EXP','E7000'),('Final consumption','FC_E','E7000')]:
        amounts.append([label]+[f(vol[c,b,code]/1000,2) for c in ['CZ','NL']])
    out['volumes']=table(['2025, TWh','Czechia','Netherlands'],amounts)
    reg=get('regions')
    out['powerregions']=table(['Region, 2025','Output','Brown coal','Industry','Homes'],[[r['region'].replace(' kraj','').replace('Hlavní město Praha','Praha')]+[f(r[k],0) for k in ('gross_gwh','brown_coal','industry','households')]for r in reg], 'regions')
    q={(r['measure'],r['unit']):D(r['2026_H1']) for r in get('queue')}
    data=[]
    for k,n in [('conditions','Connection conditions'),('other','Cooperation or papers'),('system','Capacity or reliability'),('refused','All refusals')]:
        line=[n]
        for u in ['count','MW']:line.extend([f(q[k,u],0),f(100*q[k,u]/q['refused',u],1)+'%'])
        data.append(line)
    out['gridreasons']=table(['H1 2026','Count','Share','MW','Share'],data)
    out['vn']=table(['Booked kW','Peak kW','T1','T2','Excess','Combined'],[[f(x,0) for x in list(r.values())[2:]]for r in get('plant-cases') if r['area']=='ČEZ' and r['voltage']=='VN'])
    g=get('grants')
    def aggregate(name,group):
        return [name,f(len(group),0),f(sum(bool(r['actual_end'])for r in group),0),f(sum(r['planned_end']>'2026-10-31' for r in group),0),f(sum(D(r['eu'])for r in group if r['eu'])/1000000,1)]
    out['efficiency']=table(['At first of','Projects','End filled','Later plan','EU CZK m'],[aggregate(m,[a for a in g if int(a['snapshot'][5:7])==i]) for i,m in enumerate('June July August September October November December'.split(),6)])
    out['powerstaff']=table(['Review','Hours','CZK/h','CZK'],[[r['work'],int(r['units'])*int(r['hours_each']),f(r['rate_czk'],0),f(r['estimated_czk'],0)] for r in get('staff')])
    return out
