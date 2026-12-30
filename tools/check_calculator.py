"""Exercise the Czech electricity examples against the Python case files."""
def verify(browser,content,rows):
    p=browser.new_page()
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(content)
    def cases(name):
        return p.evaluate("""examples=>examples.map(vals=>{
            for (const [k,v] of Object.entries(vals))document.getElementById(k).value=v
            document.querySelector('#inputs').dispatchEvent(new Event('input'))
            return [...document.querySelectorAll('#lines td')].map(e=>Number(e.dataset.value))
        })""",name)
    def compare(result,expected):
        for a,b in zip(result,expected,strict=True):
            for x,y in zip(a,b,strict=True):
                assert abs(x-float(y))<.00001,(a,b)
    sample=rows('power-home-cases')
    data=[dict(year=r['year'],region=r['area'],breaker=r['breaker_upper_a'],use=r['kwh']) for r in sample]
    compare([v[-2:]for v in cases(data)],[[r['d01d_czk'],r['d02d_czk']] for r in sample])
    for n in ('','-10','3000.12','200001'):
        p.fill('#use',n)
        assert p.is_visible('#error') and not p.is_visible('#report')
    p.click('button[type=reset]')
    p.wait_for_function("document.querySelector('#use').value==='3000'&&!document.querySelector('#report').hidden")
    assert '338' in p.inner_text('#lead') and 'D02d' in p.inner_text('#lead')
    for section in ['home','plant']:
        if section=='plant':
            p.click('#plantTab')
            p.wait_for_selector('#peak')
            pick={(r['area'],r['voltage']):str(i) for i,r in enumerate(rows('power-vn'))}
            sample=rows('power-plant-cases')
            data=[dict(company=pick[r['area'],r['voltage']],book=r['reserved_kw'],plan=r['reserved_kw'],peak=r['peak_kw']) for r in sample]
            compare([v[::2]for v in cases(data)],[list(r.values())[4:]for r in sample])
            p.fill('#book','0')
            assert p.is_visible('#error') and not p.is_visible('#report')
            p.click('button[type=reset]')
            p.wait_for_function("document.querySelector('#book').value==='2000'&&!document.querySelector('#report').hidden")
            assert 'sníží' in p.inner_text('#lead')
            p.fill('#peak','1700')
            assert 'zvýší' in p.inner_text('#lead')
        for w in [320,380,768,1180]:
            p.set_viewport_size(dict(width=w,height=1050))
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if w in [380,1180]:
                p.screenshot(path=f'output/power-{section}-{w}.png',full_page=True)
    p.click('#homeTab')
    p.wait_for_selector('#use')
    assert 'D02d' in p.inner_text('#lead') and not errors
    p.close()
    print('All 240 household, 40 plant cases, input errors, resets and views passed.')
