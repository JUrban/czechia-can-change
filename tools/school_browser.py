"""Build the offline admissions lookup and check its results against independent aggregates."""
from pathlib import Path

def render(schools,embed):
    data=[]
    for r in schools:
        if r['sample']!='1':
            continue
        data.append([r[x] for x in ('round','area','region','orp','orp_name','founder')]+
                    [r['route']+'-'+r['grade'],r['type'],r['grade']]+
                    [int(r[x]) if r[x] else None for x in ('places','apps','first','admitted','first_admitted')]+
                    [r[x] for x in ('school','town','subject','focus','kkov')])
    return Path('tools/schools.html').read_text().replace('@@ROWS@@',embed(data))

def verify(p,document,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(document)
    assert not errors,errors
    def check(n,cap,first,admitted,first_admitted):
        assert p.evaluate("filtered.length")==n
        got=p.locator('#total td').all_text_contents()
        assert [int(''.join(i.split())) for i in got]==[cap,first,first-cap,admitted,first_admitted],got
    for w in [320,380,768,1180]:
        p.set_viewport_size(dict(width=w,height=1050))
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),w
        if w in [380,1180]:
            p.screenshot(path=f'output/schools-{w}.png')
    check(108,4569,4249,3238,2457)
    assert p.locator('#sectors tr').count()==3
    assert 'méně' in p.inner_text('#sentence')
    p.click('#public')
    check(58,2394,3400,2315,1867)
    assert 'více' in p.inner_text('#sentence')
    p.fill('#q','patocky')
    check(1,60,152,60,58)
    p.fill('#q','nenalezena-skola')
    assert p.locator('article').count()==0 and 'nic není' in p.inner_text('#sentence')
    p.click('#start')
    p.fill('#q','amazon')
    check(1,120,58,52,36)
    p.click('#moravia')
    check(44,1347,1029,1003,681)
    p.select_option('#orp','6203')
    check(24,796,661,640,413)
    p.click('#more')
    assert p.locator('article').count()==24 and p.is_hidden('#more')
    p.select_option('#area','CZ010')
    assert p.input_value('#orp')==''
    p.click('#all')
    for rnd,n,missing in [('1',5738,247),('2',2453,1159)]:
        p.select_option('#round',rnd)
        assert p.evaluate('filtered.length')==n
        assert p.is_visible('#warning')
        assert p.evaluate('totals(filtered).places-totals(filtered).observed')==missing
    # Compare every regional and national course total in both rounds with the tables.
    for kind in ['regions','routes']:
        records=rows('school-'+kind)
        results=p.evaluate('''items=>items.map(i=>totals(data.filter(r=>r.key===i.route+'-'+i.grade&&r.rnd===i.round&&(!i.area||i.area===r.reg))))''',records)
        for t,r in zip(results,records,strict=True):
            for k,v in t.items():
                col='first_admitted' if k=='firstAdmitted' else k
                assert v==int(r[col]),(col,t,r)
    p.select_option('#route','GY4-9')
    check(98,1790,627,573,483)
    assert p.is_hidden('#warning')
    assert not errors,errors
    p.close()
    print('School search, admissions by region and course, missing outcomes and small screens verified.')
