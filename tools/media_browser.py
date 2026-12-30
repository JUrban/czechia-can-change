"""Exercise the stand-alone Czech media calculator against all three scenario files."""
def verify(p,doc,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(doc)
    assert not errors,errors
    for w in [320,380,768,1180]:
        p.set_viewport_size(dict(width=w,height=1050))
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),w
        assert p.locator('#timeline tbody tr').count()==9
    for file,expression in [
        ("switch","t=>transition(+t.first_month_or_13,+t.tv_avoided_pct)"),
        ("relief","t=>relief(+t.pair_households,+t.effective_pct,+t.months)"),
        ("index","t=>schedule(Array(10).fill(+t.rate_bp),methods.indexOf(t.variant))[+t.grant_year-2028]")]:
        tests=rows("media-"+file)
        results=p.evaluate("tests=>tests.map("+expression+")",tests)
        for out,row in zip(results,tests,strict=True):
            expected=list(row.values())[2:] if file=="index" else row.values()
            assert out==list(map(int,expected)),(out,row)
    assert p.inner_text("#total")=="3 903 796 000 Kč"
    p.select_option("#offset","50")
    assert p.inner_text("#tvGap")=="626 818 750 Kč"
    p.click("#full")
    assert p.inner_text("#saving")=="2 460 Kč"
    p.click("#none")
    assert p.inner_text("#total")==p.inner_text("#radioGap")=="0 Kč"
    p.select_option("#share","0")
    assert p.inner_text("#relief")=="0 Kč"
    p.select_option("#share","100")
    p.select_option("#duration","12")
    assert p.inner_text("#relief")=="1 476,000 až 1 525,200 mil. Kč"
    p.click("#edge")
    assert p.locator("#timeline tr .hit").count()==0
    p.click("#high")
    assert p.locator("#timeline tr .hit").count()==3
    for invalid in ("","0.001","-11","50,01","1e1","NaN","x"):
        p.fill("#i2028",invalid)
        assert p.inner_text("#warning") and not p.inner_text("#timeline")
    p.fill("#i2028","0.25")
    assert not p.inner_text("#warning")
    p.click("#flat")
    p.select_option("#year","2030")
    assert p.locator("#summary b").all_text_contents()==["7 807 592 000 Kč","8 588 351 200 Kč","7 807 592 000 Kč","8 407 922 631 Kč"]
    p.select_option("#year","2036")
    assert p.locator("#summary b").first.inner_text()=="9 447 186 320 Kč"
    assert not errors,errors
    print("Public media verified for 39 switch, 60 household and 324 inflation cases, input errors and strict thresholds.")
    p.close()
