"""Exhibits for the road safety chapter. All currency here is CZK."""
from decimal import Decimal as D

def tables(rows,f,table):
    out={}
    a={(r['country'],r['series'],r['year']):r for r in rows('road-burden')}
    lines=[]
    for geo,s,label in [('CZE','yearbook','Czechia'),('NLD','national','Netherlands, CBS'),
                        ('NLD','CARE','Netherlands, CARE'),('SGP','police','Singapore')]:
        line=[label]
        for yr in ['2019','2025']:
            r=a[geo,s,yr]
            line.extend([r['deaths'],f(r['per_million'],1)])
        lines.append(line)
    out['roadcompare']=table(['Series','2019 deaths','Per million','2025 deaths','Per million'],lines)
    lines=[]
    for geo,s,label in [('CZE','yearbook','Czechia'),('NLD','national','Netherlands, CBS'),('NLD','CARE','Netherlands, CARE')]:
        r=a[geo,s,'2024']
        km=D(r['territory_m_vkm'])
        lines.append([label,r['deaths'],f(km/1000,3),f(1000000*km/D(r['population']),0),f(r['per_bn_territory'],2)])
    out['roadexposure']=table(['2024','Deaths','Billion veh-km','Veh-km / person','Deaths / bn veh-km'],lines)
    lines=[]
    for r in rows('road-review'):
        name=r['region'].replace('Hl.m. Praha','Praha').replace('Celkem ČR','Czechia').removesuffix(' kraj')
        lines.append([name]+[f(r[k],0) for k in ('crashes_2020_22','crashes_2023_25','deaths_2020_22','deaths_2023_25')]+[f"{int(r['delta_deaths']):+d}"])
    out['roadareas']=table(['Region','Crashes A','Crashes B','Deaths A','Deaths B','Change in deaths'],lines,'regions')
    lines=[]
    for r in rows('road-districts'):
        lines.append([r['district'],r['sections'],r['km']]+[f(r[k],0) for k in ('net_czk','net_per_section','net_per_km')])
    out['roadprices']=table(['District','Sections','km','Net price','Per section','Per km'],lines)
    dates=['10 weeks from effect to draft','60 days from call','40 days from effect to draft',
           '3 months from effect¹','100 days after written call delivered','12 weeks from effect to draft']
    out['roadclocks']=table(['Office area','First delivery term','CZK ex VAT'],
        [[r['area'],d,f(r['net_czk'],0)] for r,d in zip(rows('road-orders')[1:7],dates,strict=True)],'changes')
    return out
