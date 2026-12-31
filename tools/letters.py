"""Two fictional cases. No arbitrary dates or personal inputs."""
from division import STYLE

pages=('dopis.html','letter.html')


def render(i):
    def t(c,e):return (c,e)[i]
    lang=t('cs','en')
    root='index.html#s00'+'ce'[i]+'08s1'
    title=t('Přijde dopis?', 'Will a letter come?')
    login=''.join(f'<button value="{v}">{v}{t(". 1."," Jan")}</button>' for v in (11,13,18,19,20))
    variants=[t('Zbývá 3 000 Kč','CZK 3,000 left'),t('Pokles na nulu','Reduced to zero'),t('Zamítnuto','Refused')]
    options=''.join(f'<button value="{j}">{v}</button>' for j,v in enumerate(variants))
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<style>{STYLE}
nav{{gap:1em}}nav a:last-child{{flex:none}}a,h1,h2,button,dt{{overflow-wrap:anywhere}}
button[aria-pressed=true]{{background:#00695d;color:white}}strong{{white-space:normal}}
.result{{border-left:.4em solid #ecb354}}small{{font-size:.85rem}}
.bar{{height:.8rem;background:#eceae2;margin:.3rem 0 .8rem}}
.bar span{{display:block;height:100%;background:#03675b}}.bar #bar2{{background:#b04d14}}
#pair{{display:grid;grid-template-columns:1fr 1fr;gap:.8em;font-size:.95em}}
#pair b{{display:block;font-size:1.65em;font-variant-numeric:tabular-nums}}
#pair div{{padding:.65em;background:#ecf5f0;border-bottom:3px solid #00695d}}
[hidden],.print{{display:none}}
@media print{{#start{{break-before:page}}.print{{display:block}}.bar{{display:none}}
main{{font-size:12pt}}.result{{border:0}}.print p{{padding:1.4em 0;border-bottom:1px solid #6b7479}}}}
</style>
<main><nav><a href="{root}">← {t('Případ a prameny','Case and sources')}</a><a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Dvě smyšlené situace pro poradu. Skutečnou lhůtu zde nelze určit. V živé věci si ihned zajistěte odbornou pomoc.', 'Two fictional cases for a staff meeting. This exercise cannot determine a real deadline. Seek qualified help immediately in a live case.')}</p>
<noscript>{t('Zapněte JavaScript nebo použijte příklady v textu.','Enable JavaScript or use the worked examples in the paper.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Odvolání','Appeal')}</small>
<h2>{t('Kterým dnem začít?', 'Which day starts the count?')}</h2>
<p>{t('Obě domácnosti jsou bez zpřístupněné datové schránky. První vyloučila doručování do Jendy, druhá je používá. Rozhodnutí je ve spise 11. ledna 2027 a u druhé domácnosti téhož dne v Jendě. Předpokládáme řádné poučení, funkční upozornění a nezměněná pravidla.', 'Neither household has an active official data mailbox. The first opted out of delivery through Jenda. The second uses it. Entry in the file and delivery into the second household’s account both occur on 11 January 2027. Assume proper instructions, working alerts and unchanged rules.')}</p>
<p class="steps" id="cases">{options}</p>
<div id="login"><b>{t('První přihlášení druhé domácnosti','Second household’s first login')}</b>
<div class="steps" id="dates">{login}</div></div>
<div aria-live="polite"><p><strong id="mode"></strong> · <span id="event"></span></p>
<div id="answers"><p>{t('Poslední den v příkladu','Last day in this example')}</p>
<div id="pair"><div>{t('Bez Jendy','Opted out')}<b>{t('10. 2.', '10 Feb')}</b></div>
<div>{t('V Jendě','In Jenda')}<b id="end"></b></div></div>
<p>{t('Počet dnů navíc u druhé domácnosti','Extra days for the second household')} <b id="gap"></b></p></div>
<p class="result" id="why"></p></div>
<p>{t('Pracujeme jen s přihlášeními před desetidenní fikcí doručení. Nečekejte na výplatu. Ptejte se i na přístup k důvodům.', 'Logins here all precede the ten-day deemed service rule. Avoid waiting for payment. Ask how to get the reasons too.')}</p>
<a href="{root}d">{t('Porovnat se zněním před změnou','Compare with the original bill')}</a>
<div class="print"><p>{t('Který záznam budu potřebovat?', 'Which record do I need?')}</p>
<p>{t('Jak pomůžeme bez přihlášení?', 'How will we help someone offline?')}</p></div></section>
<section id="start"><small>02 &nbsp; / &nbsp; {t('První žádost','First application')}</small>
<h2>{t('Sedmdesát hodin do února', 'Seventy hours to February')}</h2>
<p>{t('Pátek 29. ledna 2027 v 10 hodin. Paní je v knihovně v Liberci. Nemá elektronickou identitu. Další uvedené úřední hodiny místního pracoviště jsou od pondělí 1. února v 8 hodin. Co se změní u nové žádosti?', 'Friday 29 January 2027 at 10 am. A visitor at Liberec library has no electronic identity. The local office next lists public hours from Monday 1 February at 8 am. What changes for a new application?')}</p>
<p>{t('Započitatelný příjem v listopadu i prosinci je 18 000 Kč. Změňte příjmy v říjnu a lednu.', 'Assessable income in November and December is CZK 18,000 each. Change October and January income.')}</p>
<div class="steps" id="swap"><button value="0">{t('Pokles','Falling')}</button><button value="1">{t('Růst','Rising')}</button><button value="2">{t('Beze změny','Flat')}</button></div>
<div aria-live="polite"><dl><dt>{t('Říjen','October')}</dt><dd id="oct"></dd><dt>{t('Leden','January')}</dt><dd id="jan"></dd></dl>
<p>{t('Průměr za tři předchozí měsíce v Kč','Mean for the preceding three months in CZK')}</p>
{t('Podání v lednu','January filing')} · <b id="a"></b><div class="bar"><span id="bar1"></span></div>
{t('Podání v únoru','February filing')} · <b id="b"></b><div class="bar"><span id="bar2"></span></div>
<p class="result">{t('Rozdíl průměrů','Change in mean')} <b id="delta"></b>. {t('I při stejném průměru může únorové podání připravit domácnost o leden. Výši dávky zde nepočítáme.', 'Even with equal means, filing in February can cost the household January. No award amount is calculated here.')}</p></div>
<p>{t('Kdo dnes ověří, zda ji ještě může přijmout jiné pracoviště? Otevírací dobu a rozsah pomoci ověřte před cestou.', 'Who checks today whether another office can take her application? Confirm hours and authority before travel.')}</p>
<a href="{root}g">{t('Tři služby v knihovně','Three library services')}</a>
<div class="print"><p>{t('Kdo může žádost přijmout?', 'Who can receive the application?')}</p><p>{t('Co může počkat?', 'What could wait?')}</p></div></section>
</main><script>
const at=id=>document.getElementById(id), cs=document.documentElement.lang==='cs';
const why=[
'{t("Při snížení z 5 000 Kč na kladnou částku může první domácnosti běžet čas už od vložení do spisu. U druhé jej zde spouští přihlášení.","For a cut from CZK 5,000 to a positive amount the first household can be on the clock from entry in the file. Here login starts time for the second.")}',
'{t("U první domácnosti se výslovně vyžaduje i pošta. Vyžádejte si písemný výklad vztahu §85 a §87 bez prodlení. Nespoléhejte na delší čas.","Postal delivery is expressly required for the first household. Obtain written advice on §§85 and 87 immediately. Do not assume more time.")}',
'{t("Ověřte skutečné doručení. U první domácnosti hledejte doklad o doručení poštou. Pravidlo pro přiznání dávky nelze použít automaticky.","Verify actual service. Look for proof of postal delivery for the first household. The rule for an award cannot simply be applied.")}'];
const values={{cases:0,dates:18,swap:0}};
function update(){{
 for(const [k,v] of Object.entries(values))for(const el of at(k).children)el.setAttribute('aria-pressed',+el.value===v);
 const {{cases:c,dates:d,swap:s}}=values;
 for(const id of ['login','answers'])at(id).hidden=c!==0;
 at('mode').textContent=at('cases').children[c].textContent;
 at('event').textContent=c?(cs?'Ověřte podklady':'Check records'):(cs?'Přihlášení '+d+'. ledna':'Login '+d+' January');
 at('end').textContent=c?'':d-1+(cs?'. 2.':' Feb');
 at('gap').textContent=c?'':d-11;
 at('why').textContent=why[c];
 const fmt=n=>n.toLocaleString(cs?'cs-CZ':'en-GB');
 const [oct,jan]=[[21000,12000],[12000,21000],[18000,18000]][s];
 const a=(oct+36000)/3,b=(jan+36000)/3;
 for(const [k,v] of Object.entries({{oct,jan,a,b,delta:b-a}}))at(k).textContent=fmt(v);
 at('bar1').style.width=a/210+'%';at('bar2').style.width=b/210+'%';
}}
for(const k of Object.keys(values))for(const el of at(k).children)el.onclick=()=>{{values[k]=+el.value;update()}};
update();
</script></html>"""
def check(browser,out):
    from datetime import date,timedelta
    from io import BytesIO
    from pypdf import PdfReader
    for name in pages:
        p=browser.new_page(viewport=dict(width=320,height=820))
        p.set_content((out/name).read_text())
        def click(key,j):
            button=p.locator('#'+key+' button').nth(j)
            button.click()
            assert button.get_attribute('aria-pressed')=='true'
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        for j,d in enumerate((11,13,18,19,20)):
            click('dates',j)
            end=date(2027,1,d)+timedelta(days=30)
            assert end.month==2 and end.weekday()<5
            assert int(p.locator('#end').text_content()[:2])==end.day
            assert int(p.locator('#gap').text_content())==d-11
        for j,width in enumerate([320,375,1100]):
            p.set_viewport_size(dict(width=width,height=820))
            for c in (1,2,0):
                click('cases',c)
                assert p.locator('#answers').is_visible()==(c==0)
                assert bool(p.locator('#end').text_content())==(c==0)
            click('swap',j)
            a,b=((19000,16000),(16000,19000),(18000,18000))[j]
            def amount(k):
                return int(''.join(d for d in p.locator('#'+k).text_content() if d in '-0123456789'))
            assert [amount(k) for k in ['a','b','delta']]==[a,b,b-a]
        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(pdf.pages)==2 and '19' in pdf.pages[0].extract_text() and '18' in pdf.pages[1].extract_text()
        p.close()
    print('Five logins, two exceptions and three income profiles checked in Czech and English on mobile and in print.')
