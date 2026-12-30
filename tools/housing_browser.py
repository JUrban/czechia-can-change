"""Exercise the calculator without a network or server."""
def verify(p,doc,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(doc)
    assert not errors,errors
    for w in [320,380,768,1180]:
        p.set_viewport_size(dict(width=w,height=1050))
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),w
    trials=rows("housing-life")
    results=p.evaluate("""tests=>tests.map(t=>{
        const i=t.strategy==='repair'?0:1;
        by('rate').value=t.real_rate_pct;
        const values=Object.values(t).slice(2,11);
        labels.forEach(([key],j)=>by(key+i).value=values[j]);
        const out=estimate(i,get('rate'));
        return out.unit===null?'':String(Math.round(out.unit));
    })""",trials)
    assert results==[t['czk_per_extra_occupied_year'] for t in trials]
    cases=rows('housing-floor')
    assert p.evaluate("""cases=>cases.map(c=>{
        const a=c.shared_to_housing_m2;
        return areaPreset(c.housing_exclusive_m2,c.other_exclusive_m2,c.shared_m2,a,a==='?'?'unknown':a===''?'ratio':'actual')
    })""",cases)==[c['test'] for c in cases]
    p.click('#base')
    assert 'oprava' in p.inner_text('#verdict')
    p.click('#four')
    assert 'novostavba' in p.inner_text('#verdict')
    p.fill('#o0','101')
    assert p.locator('#bands').is_hidden()
    p.fill('#o0','95,0')
    p.fill('#d0','29')
    assert 'Bez přírůstku' in p.inner_text('#repair')
    p.click('#equal')
    assert p.get_attribute('#areaOut','data-check')=='no'
    p.fill('#assigned','500,01')
    assert p.get_attribute('#areaOut','data-check')=='yes'
    p.fill('#assigned','1000,01')
    assert p.get_attribute('#areaOut','data-check')=='invalid'
    p.click('#proportion')
    assert p.get_attribute('#areaOut','data-check')=='no' and p.is_disabled('#assigned')
    p.select_option('#mode','unknown')
    assert p.get_attribute('#areaOut','data-check')=='verify'
    assert not errors,errors
    p.close()
    print('Housing calculator matches 240 scenarios and 11 area cases, mobile checks passed.')
