"""Independent classroom handouts and a pair of attendance examples."""
from lxml import html
from division import STYLE

pages=('kurz.html','course.html')


def render(i,parts):
    def t(c,e):
        return (c,e)[i]
    lang=t('cs','en')
    key='00'+t('c','e')+'09t1'
    ref='index.html#s'+key
    book={row[0]:row[3:] for row in parts}
    def read(suffix):
        return html.fragment_fromstring(book[key+suffix][1],create_parent='div')
    def string(nodes):
        return ''.join(html.tostring(n,encoding='unicode') for n in nodes)
    def single(nodes,tag):
        return next(j for j,n in enumerate(nodes) if n.tag==tag)
    a,b,r=read('n'),read('o'),read('p')
    rules=string(a[:single(a,'h2')])
    assert len(b.xpath('./h2'))==2 and len(r.xpath('./h2'))==4
    first,second=[j for j,n in enumerate(b) if n.tag=='h2']
    exercise=[a[single(a,'h2')+1:],b[first+1:second],b[second+1:]]
    slides=''
    for letter,nodes in zip('ABC',exercise):
        assert len(nodes)==2
        stage=t('Sada ','Set ')+letter
        slides+=f"""<section id="{letter}" {'hidden' if letter!='A' else ''}>
<small>{stage} &nbsp; / &nbsp; 20 min</small><h2>{t('Co předáte nákupčímu?','What goes to the buyer?')}</h2>
{rules}<div class="orders">{string(nodes)}</div>
<div class="lines">{t('Rozhodnutí, zdroj, cena a další krok','Decision, source, cost and next action')}</div></section>"""
    cut=[n for n,elem in enumerate(r) if elem.tag=='h2'][1]
    lesson=f"""<section hidden id="R"><small>{t('Výuka','Lesson')} &nbsp; / &nbsp; 30 min</small>
<h2>{book[key+'p'][0]}</h2>{string(r[:cut])}
<button id="show" aria-controls="change" aria-expanded="false">{t('Přidat druhý doklad','Show the second document')}</button>
<div id="change" hidden>{string(r[cut:])}</div></section>"""
    title=t('Kurz a první úkol','The course and the first task')
    names=[('A','A'),('B','B'),('C','C'),('R',t('Výuka','Lesson')),('key',t('Klíč','Key')),('model',t('Docházka','Attendance'))]
    buttons=''.join(f'<button data-page="{name}" aria-controls="{name}" aria-pressed="false">{word}</button>' for name,word in names)
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}{CSS}</style>
<main><nav><a href="{ref}">← {book[key][0]}</a>
<a id="locale" href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p class="instructions">{t('Sadu A rozdejte na začátku, B za 14 dnů a C po šesti týdnech. Výuku vložte jednou, po A nebo B. Klíč nechte hodnotitelům. Docházku lze počítat samostatně.', 'Use A at the start, B on day 14 and C at six weeks. Insert the lesson once after A or B. Keep the key for the readers. The attendance examples work separately.')}</p>
<noscript>{t('Pro přepínání zapněte JavaScript nebo si otevřete','Enable JavaScript to switch tasks or open the')} <a href="{pages[i][:-5]}.pdf">PDF</a>.</noscript>
<div class="steps">{buttons}</div>
{slides}{lesson}
<section id="key" hidden><small>{t('Jen pro hodnotitele','For readers only')}</small><h2>{book[key+'q'][0]}</h2>{book[key+'q'][1]}</section>
<section id="model" hidden>
<small>{t('Příklady z podmínek 6. 11. 2026','Examples from the terms of 6 November 2026')}</small>
<h2>{t('Stačí čtyřicet hodin?','Are forty hours enough?')}</h2>
<p>{t('Běžná účast musí dosáhnout 40 celých hodin a zároveň 80 % výuky. Posuzujeme jen čas. Ověření, evidence a další podmínky se řeší zvlášť.','Ordinary attendance must reach both 40 hours and 80% of class time. This checks time alone. Assessment, registration and other conditions are separate.')}</p>
<label for="total">{t('Hodin výuky','Scheduled hours')}<output id="lengthValue" for="total"></output></label>
<input id="total" type="range" min="40" max="100" step="1" value="60">
<label for="actual">{t('Skutečná účast','Hours attended')}<output id="hoursValue" for="actual"></output></label>
<input id="actual" type="range" min="0" max="60" step="1" value="40">
<div class="steps" aria-label="{t('Příklady','Examples')}"><button data-pair="39,45">39 / 45</button><button data-pair="40,50">40 / 50</button><button data-pair="40,60">40 / 60</button></div>
<p class="result" id="ordinary" aria-live="polite"></p>
<h2>{t('Jiný případ • vážné důvody','Separate case • serious reasons')}</h2>
<p>{t('Plná podpora pro nízkopříjmovou skupinu 20 000 Kč, trvající evidence, účast 30 z 50 hodin. Pro výpočet předpokládáme, že úřad použije zvláštní pravidlo z bodu 10 podmínek. Kolik z deseti sporných hodin uznal?', 'Full low-income support of CZK 20,000, continuous registration, attendance 30 of 50 hours. Assume the office applies the special rule in point 10 of the terms. How many of ten disputed hours did it accept?')}</p>
<label for="accepted">{t('Uznané hodiny navíc','Additional hours accepted')}<output id="extra" for="accepted"></output></label>
<input id="accepted" type="range" min="0" max="10" value="10" step="1">
<p class="result" id="partial" aria-live="polite"></p>
<p>{t('Skutečná účast zůstává 30 hodin. Výpočet neurčuje, kdo co dluží. Úřad musí vyřešit rozpor mezi poučením a podmínkami včetně bodu 38.', 'Attendance remains 30 hours. The calculation cannot tell us who owes what. The office needs to resolve conflicting guidance including point 38.')}</p>
<a href="{ref}c">{t('Porovnat oba dokumenty','Compare the two documents')} →</a></section>
<div class="steps"><button id="print">{t('Tisk tohoto listu','Print this sheet')}</button>
<a href="{ref}r">{t('Jak vést pokus','How to run the trial')} →</a></div>
<footer>{t('Modelové situace. Odpovědi pište na papír. Výpočty probíhají v prohlížeči.', 'Fictional examples. Use paper for your answers. Calculations run locally.')}</footer>
</main><script>{SCRIPT}</script></html>"""


CSS="""
[hidden]{display:none!important}
nav{column-gap:1rem}
.steps{align-items:center}
button[aria-pressed=true]{background:#102d43;color:white;border-color:#102d43}
h2{font-size:clamp(1.35rem,5vw,1.66rem)}
.orders{border-top:1px solid #00695d}
strong,td{white-space:normal;text-align:left}
th,td{vertical-align:top;padding:.55em .45em .55em 0;overflow-wrap:anywhere}
th+th{text-align:left}
blockquote{margin:1em 0;border-left:.3em solid #00695d;padding:.24em 1em;background:#f4f3ec}
#change{padding-top:.8em}
.lines{display:none}
footer{padding:1.55em 0;font-size:.88em}
@media print{
.instructions,button,footer,noscript{display:none}
.lines{display:block;color:#567;margin-top:1.5em}
.lines:after{content:'';display:block;height:53mm;background:repeating-linear-gradient(white 0,white 9mm,#bdd5d0 9.1mm,#bdd5d0 9.3mm)}
th,td{padding:.44em .7em .44em 0}
body{font-size:11pt}
}
"""


SCRIPT="""
const id=x=>document.getElementById(x);
const cs=document.documentElement.lang==='cs',t=(c,e)=>cs?c:e;
const inputs=['total','actual','accepted'];
function hours(){
  const n=Number(id('total').value);
  id('actual').max=String(n);
  const a=Number(id('actual').value);
  id('hoursValue').value=a;
  id('lengthValue').value=n;
  const need=Math.max(40,Math.ceil(4*n/5));
  id('ordinary').textContent=a+' / '+n+' · '+t('Minimum ','Minimum ')+need+' h. '+
    (a>=need?t('Splněny obě časové podmínky.','Both time conditions met.'):
      t('Chybí ','Short by ')+(need-a)+' h.');
  const k=Number(id('accepted').value);
  id('extra').value=k;
  id('partial').textContent='(30 + '+k+') / 50 = '+(60+2*k)+' %. '+
    (k===10?t('Od úřadu by vyšlo 16 000 Kč. Do ceny chybí 4 000 Kč.',
              'The conditional public payment is CZK 16,000. The gap is CZK 4,000.'):
            t('Pod 80 %. Tento výpočet poměrné části nelze použít.',
              'Below 80%. This partial-payment calculation cannot be used.'));
}
for(const name of inputs) id(name).oninput=hours;
for(const btn of document.querySelectorAll('[data-pair]'))btn.onclick=()=>{
  const [a,n]=btn.dataset.pair.split(',');
  id('total').value=id('actual').max=n;
  id('actual').value=a;
  hours();
};
function amendment(yes){
  id('change').hidden=!yes;
  id('show').setAttribute('aria-expanded',String(yes));
  id('show').textContent=yes?t('Skrýt dodatek','Hide the amendment'):t('Přidat druhý doklad','Show the second document');
}
id('show').onclick=()=>amendment(id('change').hidden);
const sections=Array.from(document.querySelectorAll('section'));
function select(page){
  if(!sections.some(x=>x.id===page))page='A';
  for(const s of sections)s.hidden=s.id!==page;
  for(const b of document.querySelectorAll('[data-page]'))b.setAttribute('aria-pressed',String(b.dataset.page===page));
  amendment(false);
  const link=id('locale');
  link.setAttribute('href',link.getAttribute('href').split('#')[0]+'#'+page);
}
for(const b of document.querySelectorAll('[data-page]'))b.onclick=()=>select(b.dataset.page);
window.addEventListener('hashchange',()=>select(location.hash.slice(1)));
id('print').onclick=()=>window.print();
hours();
select(location.hash.slice(1));
"""


def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    for language,sheet in enumerate(pages):
        p=browser.new_page()
        p.set_content((out/sheet).read_text())
        assert p.locator('#A').is_visible()
        for width in (320,390,980):
            p.set_viewport_size(dict(width=width,height=820))
            for stage in ['A','R','R2','B','C','key','model']:
                reveal=stage=='R2'
                name='R' if reveal else stage
                p.click('#show' if reveal else f'[data-page="{name}"]')
                assert p.locator('section:visible').count()==1 and p.locator('#'+name).is_visible()
                assert p.locator('#change').is_visible()==reveal
                assert p.locator('#locale').get_attribute('href').endswith('#'+name)
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(sheet,width,stage)
                if width==320:
                    pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
                    assert len(pdf.pages)==1,(sheet,stage)
                    text=''.join(pdf.pages[0].extract_text().split())
                    for letter in 'ABC':
                        assert (letter+'1.' in text)==(stage==letter),(sheet,stage,letter)
                    assert ('450' in text)==reveal
                    assert ('1,530' in text or '1530' in text)==(stage=='key')
                    assert ('4000' in text or '4,000' in text)==(stage=='model')
            if width==320:
                for pair,need in [('39,45',40),('40,50',40),('40,60',48)]:
                    p.click(f'[data-pair="{pair}"]')
                    assert f'{need} h.' in p.inner_text('#ordinary')
                results=p.evaluate("""()=>{
                  let data=[];
                  for(let n=40;n<=100;n++){
                    id('total').value=n;
                    hours();
                    for(let a=0;a<=n;a++){
                      id('actual').value=a;
                      hours();
                      data.push(id('ordinary').textContent);
                    }
                  }
                  return data;
                }""")
                for (n,a),text in zip(((n,a) for n in range(40,101) for a in range(n+1)),results,strict=True):
                    need=max(40,(4*n+4)//5)
                    assert text.startswith(f'{a} / {n} · Minimum {need} h.')
                    assert (('Splněny','Both time')[language] in text)==(a>=need)
                    if a<need:
                        assert text.endswith(f' {need-a} h.')
                p.evaluate("id('total').value=40;hours()")
                assert p.input_value('#actual')=='40'
                for k in range(11):
                    p.evaluate("k=>{id('accepted').value=k;hours()}",k)
                    result=p.inner_text('#partial')
                    assert f'{60+2*k} %' in result
                    assert (('16 000','16,000')[language] in result)==(k==10)
                    assert (('4 000','4,000')[language] in result)==(k==10)
        p.close()
        p=browser.new_page()
        p.evaluate("location.hash='model'")
        p.set_content((out/sheet).read_text())
        assert p.locator('#model').is_visible()
        p.close()
    print('14 classroom and attendance printouts, 8,662 ordinary cases and 22 special cases checked.')
