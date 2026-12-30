"""Print and web tables drawn from the frozen audit files."""
from collections import Counter
from decimal import Decimal as D
from datetime import date

def tables(rows,f,table):
    out={}
    srv=[]
    for src,title in [('DG115','Population register'),('DG117','Identity cards')]:
        d=[r for r in rows('service-steps') if r['source']==src]
        clients={r['service'] for r in d if r['origin']=='iniciovaná klientem'}
        first=sum(r['actor']=='klient' and 'začáteční' in r['phase'] and r['digital']=='ano' for r in d)
        full=sum(all(r['digital']=='ano' for r in d if r['service']==j) for j in clients)
        srv.append([title,f'{first} of {len(clients)}',f'{full} of {len(clients)}',f"{sum(r['digital']=='ano' for r in d)} of {len(d)}"])
    out['catalogue']=table(['Agenda','Digital opening','Every step digital','Digital actions'],srv,'overview')
    eu={(r['indicator'],r['country'],r['group']):f(r['pct'])+'%' for r in rows('digital-eu') if r['year']=='2026'}
    acts=[('ANYS','Use of website or app'),('12IF2','Service information'),('APR','Appointment or booking'),('POST','Official communication'),('ODC','Document request'),('BE','Benefits or entitlements')]
    out['digitaluse']=table(['Activity','CZ 16–74','NL 16–74','CZ 65–74','NL 65–74'],[[a]+[eu['I_IGOV'+k,c,g] for g in ['IND_TOTAL','Y65_74'] for c in ['CZ','NL']] for k,a in acts])
    hh={'6':'All households','10':'Everyone over 65','12':'With children','21':'Lowest income fifth','25':'Highest income fifth','16':'Town under 2,000','19':'Town of 50,000 or more'}
    d={r['row']:r for r in rows('digital-households')}
    out['phones']=table(['Czech households','Internet','Phone only','Computer or tablet'],[[label]+[f(d[i][k+'_pct'])+'%' for k in ['internet','phone_only','computer']] for i,label in hh.items()])
    cz=rows('coverage-cz')
    nl=rows('coverage-nl')
    out['broadband']=table(['Coverage in 2025','Czechia','CZ rural','Netherlands','NL rural'],[[label]+[r[ind+x]+'%' for r in [cz[0],nl[0]] for x in ['_pct','_rural_pct']] for ind,label in [('vhcn','Fixed VHCN'),('fttp','Fibre to premises'),('basic_5g','Basic 5G')]])
    out['supply']=table(['Area','Fixed VHCN','Rural VHCN','Fibre','Rural fibre'],[[r['area']]+[r[k]+'%' if r[k] else '—' for k in list(r)[1:5]] for r in sorted(cz[1:],key=lambda r:D(r['vhcn_pct']))])
    out['tariffs']=table(['Selected plan by provider','Monthly CZK','Special price, CZK'],[[r[k] for k in ('provider','standard_czk','special_czk')] for r in rows('social-pricing')])
    data=rows('broadband-projects')
    dates=sorted({r['snapshot'] for r in data})
    def mil(records,k,n=2):
        return f(sum(D(p[k]) for p in records)/10**6,n)
    def fmt(d):return date.fromisoformat(d).strftime('%d %b %Y')
    gr=[]
    for dte in dates:
        group=[r for r in data if r['snapshot']==dte]
        gr.append([fmt(dte),sum(int(p['rows']) for p in group),len(group),mil(group,'total'),mil(group,'eligible')])
    out['grantseries']=table(['List date','Rows','Projects','Total, CZK m','Eligible, CZK m'],gr)
    out['grantmoney']=table(['December register field','CZK million'],[[title,mil(group,k,3)] for k,title in [('total','Reported total costs'),('eligible','Eligible in legal acts'),('eu','Of which EU contribution'),('private','Of which private sources'),('national_public','Of which national public sources')]])
    schedules=[]
    for dte,count in sorted(Counter(p['planned_end'] for p in group).items()):
        cohort=[p for p in group if p['planned_end']==dte]
        p=cohort[0]
        schedules.append([fmt(dte),p['project'][-7:] if count==1 else 'Other 55',p['nuts3'] if count==1 else 'Multiple areas',mil(cohort,'eu')])
    out['grantdates']=table(['Planned end','Project suffix','NUTS 3','EU, CZK m'],schedules)
    out['digitalstaff']=table(['Work','Hours','CZK/h','CZK'],[[r['work'],int(r['units'])*int(r['hours_each']),f(r['rate_czk'],0),f(r['estimated_czk'],0)] for r in rows('digital-staff')])
    out['accessibility']=table(['Year','Web, in depth','Web, simplified','App checks','Statement matches'],[[r['year'],r['web_in_depth'],r['web_simplified'],r['app_checks'],r['statement_yes']+' / '+str(sum(int(r[k]) for k in ['statement_no','statement_yes','statement_unassessed']))] for r in rows('accessibility')])
    return out
