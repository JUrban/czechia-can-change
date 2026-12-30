"""Transport, service access and budget scenario exhibits."""
from decimal import Decimal as D

def tables(rows,f,table):
    out={}
    out['faretest']=table(['Sales growth','New sales','Extra cost, CZK','CZK / added single'],[
        [r['pct_volume_change']+'%',f(r['extra_singles'],0),f(r['additional_czk'],0),
         f(r['czk_per_added_single'],0) if r['czk_per_added_single'] else '—']
        for r in rows('discounts') if r['fare_gross_czk']=='80'])
    ledger=rows('bus-balance')
    fields=[('Odměna','remuneration'),('Od cestujících v IDS','ids_traveller'),('Náhrady v IDS','ids_claim'),
            ('Jiný tarif včetně náhrad','other_traveller other_claim'),('Přijaté provize','commissions_in'),
            ('Výdaje na provize a výrobu','commissions_out_and_costs'),('Pokuty','penalties'),('Doplatek','monthly_balance')]
    out['busledger']=table(['Částka','Původní','Vyšší sleva','I jiný tarif'],[
        [label]+[f(sum(int(r[k]) for k in keys.split()),0).replace(',',' ') for r in ledger] for label,keys in fields])
    s={(r['appointment'][:5],r['max_wait']):r for r in rows('pid-sensitivity') if r['day']=='2027-01-06'}
    out['clinic']=table(['Start','Can arrive','Pair, 30 min','60 min','62 min','90 min'],[
        [h,s[h,'60']['arrivals']]+[s[h,w]['pairs'] for w in ('30','60','62','90')] for h in ('08:00','10:00','13:00','15:00')])
    annual={(r['year'],r['series'],r['item']):D(r['value']) for r in rows('cz-transport')}
    out['renewals']=table(['CZK bn','Road works¹','Road upkeep','Rail works¹','Rail upkeep','Subsidies²'],[
        [y]+[f(annual[y,a,b]/1000,1) for a,b in [('investment','road'),('maintenance','road'),('investment','rail'),
                                            ('maintenance','rail'),('subsidy','total')]]
        for y in map(str,range(2020,2026))])
    data=rows('regional-travel')
    stats=[]
    for year in map(str,range(2020,2026)):
        local,depart=[sum(D(r[key]) for r in data if r['year']==year) for key in ('rail_within_thousand','rail_out_thousand')]
        total=annual[year,'rail_passengers','national']
        stats.append([year]+[f(x,1).replace('-','−') for x in (local,depart,total,total-local-depart)])
    out['railflows']=table(['Thousands','Within regions','Cross-region','Domestic','Residual'],stats)
    quarters=rows('transport-quarterly')
    def item(series):
        a,b=[sum(D(r['value']) for r in quarters if r['series']==series and r['year']==y and r['quarter']!='4')for y in ('2025','2026')]
        return [f(a/1000,2),f(b/1000,2),f(100*(b/a-1),2).replace('-','−')+'%']
    out['freight']=table(['January–September','2025','2026','Change'],[[label]+item(k) for label,k in [
        ('Rail, million tonnes','rail_tonnes'),('Rail, billion tonne-km','rail_tkm'),
        ('Road, million tonnes','road_tonnes'),('Road, billion tonne-km','road_tkm')]])
    return out
