"""Exercise the three independent home-care calculations offline."""
def verify(p,doc,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(doc)
    for w in [320,380,768,1180]:
        p.set_viewport_size(dict(width=w,height=1050))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), w
        assert p.locator('#results .bar i').count()==84
        if w in (380,1180):p.screenshot(path=f'output/homecare-{w}.png',full_page=True)
    for name,n,expr in [
      ('visits',3,'times(t[0],+t[1],+t[2])'),
      ('fees',4,'fees(...t.slice(0,4).map(Number))'),
      ('reserve',4,'reserve(...t.slice(0,4).map(Number))')]:
        tests=[list(r.values()) for r in rows('lt-'+name)]
        res=p.evaluate('r=>r.map(t=>'+expr+')',tests)
        for test,out in zip(tests,res,strict=True):
            for value,exp in zip(out,test[n:],strict=True):
                if not exp: assert value is None
                else: assert abs(value-float(exp))<.00501,(test,value,exp)
    def counts():
        return p.locator('#results strong').all_inner_texts()
    assert counts()==['24 z 28','28 z 28','14 z 28']
    assert p.inner_text('#price')=='1 925 Kč'
    p.click('#early')
    assert counts()==['28 z 28','24 z 28','28 z 28']
    p.click('#wash')
    assert p.inner_text('#price')=='1 694 Kč' and p.inner_text('#ceil')=='1 925 Kč'
    p.fill('#last','07:59')
    assert counts()==[] and p.inner_text('#error')
    p.click('#back')
    p.click('#edge')
    assert p.inner_text('#price')=='11 672,5 Kč' and '1 610 Kč' in p.inner_text('#advice')
    p.check('#free')
    assert p.inner_text('#price')=='0 Kč'
    p.click('#sync')
    for id,val in [('visits','29'),('visits','-1'),('prior',''),('prior','720'),('prior','1,5')]:
        p.fill('#'+id,val)
        assert not p.is_visible('#invoice') and p.inner_text('#bad')
        p.click('#sync')
    assert p.inner_text('#net')=='97 026,67 Kč'
    p.check('#team')
    p.check('#waive')
    assert p.inner_text('#net')==p.inner_text('#gross')=='187 093,33 Kč'
    p.select_option('#starts','0')
    assert p.inner_text('#income')=='Úhrady domácností 0 Kč'
    assert not errors,errors
    print('Home care verified for 1,094 timetable, price and staffing scenarios, four widths and invalid entries.')
    p.close()
