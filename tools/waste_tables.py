"""Data-driven exhibits and browser checks for the municipal worksheet."""
from decimal import Decimal as D
import re

def tables(rows,f,table):
    out={}
    eu={(r['country'],r['operation']):r['value'] for r in rows('waste-eu') if r['key']=='MAEU' and r['unit']=='KG_HAB' and r['year']=='2024'}
    out['mEU']=table(['2024, kg per resident','Czechia','Netherlands'],[
        [label,eu['CZ',k],eu['NL',k]] for k,label in [
        ('GEN','Generated'),('RCY_M','Material recycling'),('RCY_C_D','Composting and digestion'),('RCY','Total recycled'),
        ('RCV_E','Energy recovery'),('DSP_I','Other incineration'),('DSP_L_OTH','Landfill and other disposal')]])
    sg={(r['series'],r['year']):D(r['value'])/1000 for r in rows('waste-sg')}
    out['mSG']=table(['Thousand tonnes','2024','2025','Change'],[
        [name,f(a,0),f(b,0),f(b-a,0)] for name,key in [('All generation','1'),('All recycling','2'),('Building debris generated','1.1'),('Building debris recycled','2.1'),('Other generation','-1'),('Other recycling','-2')]
        for a,b in [[sg[key,y] if key[0]!='-' else sg[key[1],y]-sg[key[1]+'.1',y] for y in ['2024','2025']]]])
    out['mCZ']=table(['CZK million','Summary','Detail','Account 1345'],[
        [r['year']]+[f(D(r[k])/n,3) for k,n in [('fee_summary',10**6),('fee_detail',10**6),('budget_1345_k',1000)]] for r in rows('waste-ostrava')])
    out['mT']=table(['Year','Mixed produced','Removal table','Difference'],[
        [r['year'],f(r['mixed_t'],0),f(r['disposal_mixed_t'],0),f(int(r['mixed_t'])-int(r['disposal_mixed_t']),0)] for r in rows('waste-ostrava')])
    nl=rows('waste-nl')
    out['mNL']=table(['kg per resident','Total','Residual','GFT','Paper'],[
        [r['name'].split(' (')[0]]+[r[k] for k in ['total','residual','gft','paper']] for code in ['GM0363','GM0344','GM0599','GM0772'] for r in nl if r['year']=='2025' and r['code']==code])
    out['mPanel']=table(['Same places','Year','Count','All recovered','Named only'],[
        [{'all':'Complete','within_1t':'Within 1 t','named_and_burn':'Stricter'}[r['filter']],r['year'],r['municipalities'],f(r['recovered_pct'])+'%',f(r['excluding_unknown_pct'])+'%']
        for r in rows('waste-sensitivity') if r['matched']=='1'])
    food={(r['country'],r['sector']):r['value']+('*' if r['flag'] else '') for r in rows('waste-food') if r['year']=='2024' and r['unit']=='KG_HAB'}
    out['mFood']=table(['kg per resident','Czechia','Netherlands'],[
        [label,food['CZ',k],food['NL',k]] for label,k in [
        ('Primary production','A01_A03_FOOD'),('Manufacturing','C10_C11'),('Retail and distribution','G46_G47_FOOD'),
        ('Food service','I55_I56_N-S_FOOD'),('Households','HH'),('Total','TOT')]])
    out['mRates']=table(['Year','CZK/t','Packaging share','CZK for 10 t'],[
        [r['year'],f(r['rate'],0),r['share_pct']+'%',f(D(r['czk_per_t'])*10)] for r in rows('waste-rates') if r['lower']=='1001' and r['material']=='plastic'])
    out['mStaff']=table(['Review','Hours','CZK/hour','CZK'],[
        [r['activity'],str(int(r['units'])*int(r['hours_each'])),r['assumed_czk_hour'],f(r['estimated_czk'],0)] for r in rows('waste-staff')])
    out['mAccess']=table(['Residents','Municipalities','People'],[
        [r['lower']+('–'+r['upper'] if r['upper']!=r['lower'] else '') if r['upper'] else '351 or more',f(r['towns'],0),f(r['residents'],0)] for r in rows('waste-access')])
    out['mCash']=table(['Deposits paid back','Unclaimed, CZK m','Gross 15%, CZK m'],[
        [r['paid_back_pct']+'%',f(D(r['unclaimed_czk'])/10**6,0),f(D(r['gross_town_share_before_adjustments'])/10**6,0)] for r in rows('waste-cash') if r['deposit_czk']=='4'])
    return out

def verify(p,body,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(body)
    def val(k):return re.sub(r'\s','',p.locator('#'+k).inner_text())
    for width in [360,820,1180]:
        p.set_viewport_size({'width':width,'height':810})
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert val('request')=='52282Kč' and val('percent')=='56,36%' and '40t.' in val('gap') and '100t.' in val('extra')
    assert len(rows('waste-funding'))==144
    for test in rows('waste-funding'):
        price=D(test['net_czk'])*100
        actual=p.evaluate('([a,b,c,d])=>offer(a,b,c,d)',[int(test['people']),int(price),int(price*D(test['vat_rate'])),bool(int(test['payer']))])
        assert list(map(lambda x:D(str(x)),actual))==[D(test['population_limit_czk']),D(test['eligible_czk'])/2,D(test['request_czk'])]
    p.fill('#query','zator')
    assert '00296473' not in val('matches')
    p.fill('#query','00064581')
    p.click('#matches button')
    assert val('limit')=='2866450Kč' and val('request')=='60000Kč'
    p.fill('#net','90 101')
    assert val('request')=='45051Kč'
    p.fill('#vat','18 921,21')
    p.select_option('#payer','0')
    assert val('request')=='54512Kč'
    p.locator('#chosen button').first.click()
    p.click('#chosen button')
    assert p.is_visible('#error') and not p.is_visible('#results')
    p.fill('#query','zator')
    p.click('#matches button')
    assert val('limit')=='52282Kč'
    for k,v in [('net','-2'),('net','0'),('net',''),('net','12.456'),('net','2e5'),('net','2000'),('vat','-9')]:
        p.fill('#'+k,v)
        assert p.is_visible('#error')==(v!='2000')
    for k,v in [('total','529'),('total','1000'),('outside','51'),('outside','40'),('compost','-3')]:
        p.fill('#'+k,v)
        assert p.is_visible('#bad')==(v not in ('1000','40'))
    p.fill('#compost','50,0')
    p.fill('#sorted','570')
    assert val('percent')=='60,00%' and val('extra')==''
    assert not errors,errors
    p.close()
    print('All 144 funding cases, joint bid, Czech decimal inputs and separate collection worksheet passed.')
