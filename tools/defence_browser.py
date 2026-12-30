"""Exercise price comparison and ledger at several widths and against the CSV."""
def verify(p,doc,rows):
    errors=[]
    p.on("pageerror",lambda e: errors.append(str(e)))
    p.set_content(doc)
    for w in [320,380,768,1180]:
        p.set_viewport_size(dict(width=w,height=1050))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"), w
        assert p.locator("#series .time").count()==5
        if w in (380,1180):p.screenshot(path=f"output/defence-{w}.png",full_page=True)
    tests=rows("defence-terms")
    results=p.evaluate("a=>a.map(t=>terms(+t.later_price_czk,+t.contract_price_czk,+t.advance_czk,+t.upfront_cost_czk,+t.rate_bp/100,+t.months))",tests)
    for result,row in zip(results,tests,strict=True):
        assert all(abs(n-float(s))<0.00501 for n,s in zip(result,list(row.values())[-2:])),row
    assert p.inner_text("#delta")=="236 120 Kč" and "převzetí" in p.inner_text("#label")
    p.click("#early")
    assert p.inner_text("#delta")=="809 395 Kč" and "Záloha" in p.inner_text("#label")
    p.check("#absent")
    assert "Chybí" in p.inner_text("#delta") and p.is_disabled("#later") and p.inner_text("#cost")=="3 190 605 Kč"
    p.click("#reset")
    for field,value in [("advance","96000001"),("months","0"),("rate","4,9,0"),("later",""),("months","121")]:
        p.fill("#"+field,value)
        assert not p.is_visible("#results") and p.inner_text("#error")
        p.click("#reset")
    p.fill("#rate","0")
    assert p.inner_text("#cost")=="200 000 Kč"
    p.click("#mismatch")
    assert p.inner_text("#flows")=="3 mil. Kč" and p.inner_text("#groups")=="0 mil. Kč"
    p.fill("#unknown","1,5")
    assert p.inner_text("#groups").replace("−","-")=="-3,5 mil. Kč"
    p.fill("#refund","-2")
    assert not p.is_visible("#audit")
    p.click("#restore")
    assert p.inner_text("#flows")==p.inner_text("#groups")=="0 mil. Kč"
    assert not errors,errors
    print("Czech defence worksheet checked against 720 offers and missing quotes, invalid terms and ledger examples.")
    p.close()
