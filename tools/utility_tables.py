"""Typeset the results from the reviewed extracts and exercise the offline calculator."""
from decimal import Decimal as D

def tables(rows,f,table):
    out={}
    keys=['WAV','WAK']
    label=['Water','Sewer']
    data=[r for r in rows('water-summary') if r['group']=='all' and r['source'] in keys]
    out['uExposure']=table(['2024','Below','Returns','Gap, CZK m','Asset share'],[
        [label[j],f(r['below'],0),f(r['records'],0),f(D(r['short_k'])/1000),f(100*D(r['assets_below_k'])/D(r['assets_k']))+'%'] for j,r in enumerate(data)])
    panel=[r for r in rows('water-panel') if r['strict']=='1']
    out['uPanel']=table(['Matched','Both below','Newly below','Recovered','Neither'],[
        [label[j]+', '+f(r['pairs'],0)]+[f(r[t],0) for t in ['below_both','newly_below','left_below','adequate_both']] for j,r in enumerate(panel)])
    s=rows('water-stress')
    out['uStress']=table(['Higher minimum','Water gap','Sewer gap'],[
        [str(i-100)+'%']+[f(D(next(r['short_k'] for r in s if r['source']==k and int(r['minimum_index'])==i))/1000) for k in keys] for i in [100,110,120,140]])
    out['uPrices']=table(['Service','Price over','People','Model over','People'],[
        [label[j]]+[f(r[t],0) for t in ['price_over','people_price_over','scenario_over','people_scenario_over']] for j,r in enumerate(data)])
    bills={(r['city'],int(r['tariff_year'])):r for r in rows('water-bills') if r['residents']=='2' and r['annual_m3']=='100'}
    out['uCzech']=table(['Total in CZK','2026','2027','Increase'],[
        [name,f(a,0),f(b,0),f(b-a,0)] for name in ['Praha','Brno','Rychnov nad Kněžnou']
        for a,b in [[D(bills[name,i]['total']) for i in (2026,2027)]]])
    br=rows('water-brno')
    out['uBrno']=table(['2027 less 2026','Purchases','Rent','Full cost','Profit'],[
        [label[j]]+[f(D(br[2*j+1][t])-D(br[2*j][t])) for t in ['bought_m','rent_m','own_cost_m','profit_m']] for j in range(2)])
    out['uAmsterdam']=table(['EUR','Water incl. tax','Board','Tenant subtotal'],[
        [str(i)]+[bills['Amsterdam',i][t] for t in ['utility','board','total']] for i in (2026,2027)])
    out['uQuality']=table(['Zone size','Year','Samples','NMH','MH'],[
        ['Up to 5,000' if '<' in r['zone_people'] else 'Over 5,000',r['year'],f(r['samples'],0),r['nmh_per_10000'],r['mh_per_10000']] for r in rows('water-quality')])
    out['uStaff']=table(['Staff input','Hours','CZK/hour','Cost, CZK'],[
        [r['activity'],str(int(r['units'])*int(r['hours_each'])),r['assumed_czk_hour'],f(r['estimated_czk'],0)] for r in rows('water-staff')])
    return out

def verify(p,body,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(body)
    for width in [360,820,1180]:
        p.set_viewport_size({'width':width,'height':820})
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    for test in rows('water-bills'):
        amount=p.evaluate("""([v,m,n,c,t])=>{
            for (const [k,u] of Object.entries({annual:v,peak:m,people:n})){
              const e=document.getElementById(k);e.value=u;e.dispatchEvent(new Event('input'));
            }
            return document.querySelector('[data-city="'+c+'"][data-year="'+t+'"]').dataset.amount;
        }""",[test[k] for k in ['annual_m3','peak_m3','residents','city','tariff_year']])
        assert D(amount)==D(test['total']),(amount,test)
    for a,b in [('301','30'),('100','8'),('36','38'),('0','1'),('','0')]:
        p.fill('#annual',a)
        p.fill('#peak',b)
        assert p.is_visible('#error') and not p.is_visible('#results')
    p.fill('#annual','120')
    p.click('#smooth')
    assert p.input_value('#peak')=='10' and p.is_visible('#results')
    assert not errors,errors
    p.close()
    print('All 90 water bills, input limits and three screen widths checked.')
