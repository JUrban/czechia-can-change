from decimal import Decimal as D

def tables(rows,f,table):
    out={}
    proposals=rows('science-opjak')
    ai,=[r for r in proposals if r['id_suffix']=='0004582']
    pos=[]
    for name,key in [('First score carried','first_carried'),('Second assessment','second_score'),('Committee sum','combined')]:
        numbers=[int(r[key]) for r in proposals if r[key]]
        x=int(ai[key])
        pos.append([name,x,sum(n>x for n in numbers),numbers.count(x),sum(n<x for n in numbers)])
    out['scores']=table(['Among 57 cases','ČVUT','Higher','Equal','Lower'],[list(map(str,line)) for line in pos])
    out['selection']=table(['AI points','Chosen','AI funded','Unused CZK m','Next group'],[
        [r['ai_score'],r['count'],'Yes' if int(r['ai_selected']) else 'No',f(D(r['left_czk'])/1000000,2),r['blocked_count']+' at '+r['blocked_score']] for r in rows('science-selection')[:4]])
    out['cuts']=table(['Committee change','Reduction, CZK'],[[s,f(r['amount_czk'])] for s,r in zip(['Small equipment','Laboratory and other material','UMEA','Administrative team','Flat-rate costs'],rows('science-ledger'))])
    grants=rows('science-erc-cz')
    rounds=[]
    for i in range(7,11):
        group=[r for r in grants if r['source']=='RX'+str(i)]
        awards=[r for r in group if r['outcome']=='selected']
        rounds.append([str(i),str(len(group)),str(len(awards)),str(sum(D(r['recognised_czk'])>D(r['support_czk']) for r in awards)) if i<10 else 'Unknown',f(sum(D(r['support_czk']) for r in awards)/1000000,2)])
    out['ercrounds']=table(['Round','Listed','Funded','Partial awards','CZK m'],rounds)
    out['nextreason']=table(['Institution','Country','Role','EU allocation'],[[{'CZ':'Charles University','SE':'Gothenburg'}[r['country']] if r['institution']!='AI4REASON ZU' else r['institution'],r['country'],r['role'],'€'+f(r['net_eur'],0)] for r in rows('science-nextreason')])
    out['aiclass']=table(['Country','Both labels','AI 100','AI subject','Overlap'],[[r['country'],*[f(r[k],0) for k in ('both_present','ai100','ai_subject','ai100_and_subject')]] for r in rows('science-horizon-counts') if r['year']=='all' and r['country']!='SG'])
    eu=rows('science-europe')
    def pair(src,key,x,year):
        return [f(r['value'])+r['flag'] for r in eu if r['source']==src and r[key]==x and r['year']==year]
    out['spend']=table(['Performing sector','CZ, % GDP','NL, % GDP'],[[name,*pair('RES','performer',k,'2024')] for k,name in zip('BES GOV HES PNP TOTAL'.split(),['Business','Government','Higher education','Private non-profit','All sectors'])])
    out['uses']=table(['Employment size','Czechia, %','Netherlands, %'],[[name,*pair('RAEU','size',k,'2025')] for k,name in zip('10-49 50-249 GE250 GE10'.split(),['10–49','50–249','250 or more','All with 10 or more'])])
    out['labcosts']=table(['Review task','Hours','CZK per hour','CZK'],[[r['activity'],str(int(r['units'])*int(r['hours_each'])),f(r['assumed_czk_hour'],0),f(r['estimated_czk'],0)] for r in rows('science-staff')])
    return out

def verify(p,doc,rows):
    from selection import test
    p.set_content(doc)
    for switch in (True,False):
        p.locator('#fields').set_checked(switch)
        for pts in range(210,272):
            p.select_option('#points',str(pts))
            r=test(rows('science-opjak'),points=pts,fields=switch)
            assert int(p.locator('#used').get_attribute('data-cents'))==r[4]*100
            assert p.inner_text('#count')==str(r[3])+' z 52'
            assert (p.inner_text('#chosen')=='Vybrán')==bool(r[6])
    p.click('#reset')
    for target in (231,232,233):
        p.click(f'[data-p="{target}"]')
        assert p.input_value('#points')==str(target)
    p.click('[data-p="232"]')
    for w in (380,1100):
        p.set_viewport_size(dict(width=w,height=880))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/science-{w}.png',full_page=True)
    print('All 124 Czech grant scenarios agree with the independent Python calculation.')
