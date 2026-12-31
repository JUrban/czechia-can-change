"""Shared case sheets. Only the current scenario should appear on a printout."""
CSS = """
blockquote{margin:1rem 0;padding:.85rem 1rem;border-left:4px solid #00695d;background:#f4f3ec;font:1.28rem/1.48 Georgia,serif}
.record{background:#ffefd9;border-color:#a54c19}
[aria-pressed=true]{color:white;background:#00695d;border-color:#00695d}
[hidden]{display:none!important}
.write{font-size:.92em;margin-top:1.6em;color:#526675;font-weight:650}
.write:after{display:block;content:'';height:5.5em;background:repeating-linear-gradient(white 0,white calc(1.8em - 1px),#b9cbc8 calc(1.8em - 1px),#b9cbc8 1.8em)}
footer{margin-top:1rem;font-size:.86em;color:#526675}
h2:focus{outline:none}
@page{size:A4;margin:18mm}
@media print{
nav,button,div.steps{display:none!important}
section{padding:1em 0;break-inside:avoid}
h1{font-size:23pt}h2{font-size:18pt}
body{font-size:12pt;line-height:1.37}
.write:after{height:9.1em}
blockquote{font-size:14pt}
}
"""


SCRIPT = """
const all=s=>Array.from(document.querySelectorAll(s));
const cards=all('section'), stages=all('[data-page]'), records=all('[data-record]'), notes=all('.record');
function choose(n){
  records.forEach((b,k)=>b.setAttribute('aria-pressed',String(n===k)));
  notes.forEach((b,k)=>b.hidden=n!==k);
}
function show(n){
  cards.forEach((c,j)=>c.hidden=j!==n);
  stages.forEach((b,j)=>b.setAttribute('aria-pressed',String(n===j)));
  document.getElementById('locale').href=document.getElementById('locale').getAttribute('href').split('#')[0]+'#'+cards[n].id;
  choose(-1);
}
function change(n){
  show(n);
  cards[n].querySelector('h2').focus({preventScroll:true});
  cards[n].scrollIntoView({block:'nearest'});
  if(location.protocol!=='about:')history.replaceState(null,'','#'+cards[n].id);
}
function loadCard(){
  show(Math.max(0,cards.findIndex(c=>c.id===location.hash.slice(1))));
}
records.forEach((b,k)=>b.onclick=()=>choose(k));
stages.forEach((b,k)=>b.onclick=()=>change(k));
document.getElementById('restart').onclick=()=>change(0);
document.getElementById('print').onclick=()=>window.print();
window.addEventListener('hashchange',loadCard);
loadCard();
"""


def check_cards(browser, out, pages, steps):
    from io import BytesIO
    from pypdf import PdfReader
    for i, sheet in enumerate(pages):
        p = browser.new_page()
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.set_content((out/sheet).read_text())
        for width in (320,390,890):
            p.set_viewport_size(dict(width=width,height=820))
            for n,stage in enumerate(steps):
                p.click(f'[data-page="{n}"]')
                assert p.locator('section:visible').count()==1
                assert p.locator('#'+stage).is_visible()
                assert p.locator('#locale').get_attribute('href')==pages[1-i]+'#'+stage
                assert p.locator('.record:visible').count()==0
                for selected in ([-1,0,1,2] if n==2 else [-1]):
                    if selected>=0:
                        p.click(f'[data-record="{selected}"]')
                        assert p.locator('.record:visible').count()==1
                        assert p.locator('.record').nth(selected).is_visible()
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(sheet,width,stage)
                    if width==320:
                        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
                        assert len(pdf.pages)==1,(sheet,stage,selected)
                        text=''.join(pdf.pages[0].extract_text().split())
                        for j,h in enumerate(p.locator('section h2').all_text_contents()):
                            assert (''.join(h.split()) in text)==(j==n),(sheet,n,j)
                        for j,note in enumerate(p.locator('.record').all_text_contents()):
                            assert (''.join(note.split()) in text)==(j==selected),(sheet,n,selected,j)
            p.click('#restart')
            assert p.locator('#'+steps[0]).is_visible() and not errors,errors
        p.close()
    print(pages, 'all steps, all three records and separate print sheets checked.')
