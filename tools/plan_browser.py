"""Cross-check every interactive annual result and the default quarterly grid."""
def verify(p,doc,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(doc)
    for w in (320,380,768,1180):
        p.set_viewport_size(dict(width=w,height=1040))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), w
        if w in (380,1180):p.screenshot(path=f'output/plan-{w}.png',full_page=True)
    for which,n,step in [('years',6,12),('quarter',3,3)]:
        table=[list(map(int,r.values())) for r in rows('seq-'+which)]
        params=list(dict.fromkeys(tuple(r[:n]) for r in table))
        if n==3:params=[(*r,5,8000,6) for r in params]
        observed=p.evaluate('(a)=>a.flatMap(t=>model(...t,'+str(step)+'))',params)
        assert observed==[r[-10:] for r in table]
    assert p.inner_text('#work')=='4 000 400 Kč' and p.inner_text('#paid')=='3 840 400 Kč'
    assert p.inner_text('#due')=='160 000 Kč'
    assert p.locator('#quarters tr').count()==16
    p.click('#sample')
    assert '4 903 200 Kč' in p.inner_text('#tail')
    p.select_option('#lag','2')
    assert p.inner_text('#due')=='320 000 Kč'
    p.select_option('#gain','0')
    assert p.inner_text('#due')=='0 Kč'
    p.select_option('#months','0')
    p.select_option('#price','4000')
    assert p.inner_text('#paid')=='3 260 400 Kč'
    p.click('#defaults')
    assert p.inner_text('#lines tr.total td:last-child')=='5 112 000'
    assert not errors,errors
    print('Payment calendar matches all 576 cases, 192 quarters, four widths and reset controls.')
    p.close()
