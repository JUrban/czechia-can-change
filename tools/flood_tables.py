"""Tables and Czech archival lookup for the flood and recovery chapters."""
from decimal import Decimal as D

def tables(rows,f,table):
    out={}
    d=rows('flood-declarations')
    out['bela']=table(['Bělá, September','Level II, 13th','Level III, 14th'],[
        [label,*[r['declared'].split()[1].zfill(5) for r in d if r['orp']=='Jeseník' and r['water']=='Bělá' and r['scope']==key]]
        for key,label in [('local','City of Jeseník'),('district','Whole ORP')]])
    out['spacount']=table(['Annex entries','II','III','Total','Time issues'],[
        [r['region'].replace(' kraj','').replace('all','All entries'),r['stage2'],r['stage3'],r['lines'],str(int(r['lines'])-int(r['timed']))]
        for r in rows('flood-coverage') if r['region'].split()[0] in ('Moravskoslezský','Olomoucký','Liberecký','all')])
    out['clock3']=table(['Local entry','Stream','Both SEČ','Local summer'],[
        [r['location'],r['water'],f(r['if_declared_cet_min'],0),f(r['if_declared_cest_min'],0)] for r in rows('flood-pairs') if r['location'] in ('Přelouč','Loštice','Mikulovice') and r['declared_spa']=='III.'])
    h=rows('flood-history')
    years=['2013','2010','2009','2006','1997']
    out['historymin']=table(['Earlier year']+years,[['Also in 2024']+[str(sum(int(r['in_'+y] or 0) for r in h)) for y in years]])
    g=rows('flood-impact')
    out['impact']=table(['Reported estimate','Places','CZK billion'],[
        [key,str(sum(int(r['municipalities']) for r in group)),f(sum(D(r['estimate_czk']) for r in group)/10**9,3)]
        for key,group in [('Moravian-Silesian',g[:1]),('Olomouc',g[1:2]),('Other areas',g[2:]),('Regional total',g)]])
    z=[r for r in rows('flood-recovery') if r['applicant']=='Obec Zátor']
    out['zator']=table(['Application','Works','CZK requested'],[[r['application'],work,f(r['requested_czk'],0)]
        for r,work in zip(z,['Local roads','Public space and play areas','Street lighting','School building','School drainage and structure'],strict=True)])
    out['revisions']=table(['Version','Intake through','Allocation, CZK bn'],[
        [r['version'],r['intake_until'],f(D(r['allocation_czk'])/10**9,0)] for r in rows('flood-call') if r['source'] in ('FZCA','FZCA3','FZCA7','FZC')])
    out['requests']=table(['Recommended sheet','Rows','CZK sought'],[
        [r['region'].replace(' kraj',''),r['requests'],f(r['requested_czk'],0)] for r in rows('flood-region') if r['sheet']=='doporučené'])
    out['matchrates']=table(['Residents','Rate','Grant','Eligible share','Local total'],[
        [f(r['population'],0),r['rate_pct']+'%',*[f(D(r[k])/10**6,0) for k in ('base_grant_czk','own_eligible_czk','total_local_czk')]] for r in rows('flood-threshold') if r['budget_net_czk']=='16000000'])
    group=rows('flood-cash')
    out['cashrisk']=table(['Residents','1 month, peak','4 months, peak','Final cost'],[
        [f(pop,0),*[f(D(r['peak_outflow_czk'])/10**6,1) for r in group if r['population']==pop],f(D(c)/10**6,1)] for pop,c in dict((r['population'],r['final_cost_czk']) for r in group).items()])
    out['opava']=table(['Peak flow','Outlet','Krnov','Opava','Děhylov'],[['Modelled reduction','65%','62%','32%','21%']])
    out['floodhours']=table(['Activity','Hours','CZK per hour','CZK'],[
        [r['activity'],str(int(r['units'])*int(r['hours_each'])),r['assumed_czk_hour'],f(r['estimated_czk'],0)] for r in rows('flood-staff')])
    return out
def verify(p,doc,rows):
    p.set_content(doc)
    def count(n):
        assert int(p.get_attribute('#total','data-count'))==n
    count(626)
    for k,n in [('2',325),('3',301),('flag',24),('match',82)]:
        p.select_option('#filter',k)
        count(n)
    p.click('#clear')
    p.fill('#q','prelouc')
    assert '-30 / 30' in p.inner_text('#results')
    p.fill('#q','Zator')
    count(2)
    assert '14:40' in p.inner_text('#results')
    for w in (380,1100):
        p.set_viewport_size(dict(width=w,height=880))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/flood-{w}.png',full_page=True)
    p.click('#obnova')
    count(6)
    assert p.get_attribute('#total','data-recommended')=='70915324'
    p.select_option('#who','Obec Zátor')
    count(5)
    assert p.get_attribute('#total','data-recommended')=='70215324'
    p.click('#clear')
    count(596)
    assert p.get_attribute('#total','data-recommended')=='11788239581'
    for k,n in [('nedoporučené',3),('doporučené',593)]:
        p.select_option('#filter',k)
        count(n)
    p.select_option('#who','Město Jeseník')
    count(34)
    p.click('#next')
    assert p.inner_text('#page')=='11–20 z 34'
    p.click('#prev')
    assert p.inner_text('#page')=='1–10 z 34'
    p.click('#clear')
    p.fill('#q','142166')
    count(1)
    assert 'Krnov' in p.inner_text('#results') and p.is_visible('#results .issue')
    for w in (380,1100):
        p.set_viewport_size(dict(width=w,height=880))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/krnov-{w}.png',full_page=True)
    p.fill('#q','<test>')
    count(0)
    print('Flood lookup verified on mobile and desktop, both registers and timing scenarios.')
