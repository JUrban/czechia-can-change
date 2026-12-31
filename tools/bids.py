"""Two decisions for a Czech public buyer. Price comparisons in integer hundredths."""
from division import STYLE

pages = ('soutez.html','bids.html')


def render(i):
    def t(c,e): return (c,e)[i]
    ref='index.html#s00'+'ce'[i]+'04p1'
    title=t('Máme soutěžit znovu?', 'Should we invite bids again?')
    def slider(k,label,lo,hi,value):
        return f'<label for="{k}">{label}<output id="{k}Value" for="{k}"></output></label><input id="{k}" type="range" min="{lo}" max="{hi}" value="{value}">'
    return f"""<!doctype html><html lang="{t('cs','en')}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}
h1,dt,th{{overflow-wrap:anywhere}}nav{{gap:.7em}}nav a:last-child{{flex:none}}
button[aria-pressed=true]{{color:white;background:#00695d}}.result{{border-left:.42em solid #ecb354}}.result[data-win="true"]{{border-color:#65c7ad}}
.meter{{height:.7em;background:#eeeae2;position:relative}}.meter i{{display:block;background:#00695d;height:100%}}
.meter b{{position:absolute;height:1.15em;top:-.23em;width:3px;background:#a64010}}
dd{{padding-left:.6em}}
@media print{{.meter{{display:none}}.result{{border:none}}}}
</style><main><nav><a href="{ref}">← {t('Veřejné nákupy','Public purchasing')}</a>
<a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Dvě různé zakázky. Oba příklady slouží k nácviku. Přípustnost postupu a zajištění služby posuďte před výpočtem.', 'Two different purchases for rehearsal. Check legal options and continuity of service before doing the arithmetic.')}</p>
<noscript>{t('Zapněte JavaScript nebo použijte tabulky v textu.','Enable JavaScript or use the tables in the paper.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Po uzavření nabídek','After bids close')}</small>
<h2>{t('Co stojí čekání?','What does waiting cost?')}</h2>
<p>{t('Opakování stojí 80 hodin po 600 Kč v běžné pracovní době. Po dobu čekání je služba o 2 000 Kč denně dražší. Druhá soutěž může ušetřit 300 000 Kč. Při neúspěchu zůstane cena stejná.', 'Repeating takes 80 staff hours at CZK 600 during normal hours. Cover costs CZK 2,000 a day above normal. The repeat saves CZK 300,000 if successful. Otherwise the price stays the same.')}</p>
{slider('days',t('Dní navíc','Extra days'),0,150,60)}
{slider('chance',t('Šance úspory','Chance of saving'),0,100,50)}
<div aria-hidden="true" class="meter"><i></i><b></b></div>
<p id="threshold"></p>
<dl><dt>{t('Čekání navíc','Extra cover')}</dt><dd id="cover"></dd>
<dt>{t('Očekávaný dopad na rozpočet','Expected cash gain')}</dt><dd id="cash"></dd>
<dt>{t('Po ocenění času','After staff time')}</dt><dd id="net"></dd></dl>
<p role="status" id="delay" class="result"></p>
<div class="steps"><button type="button" id="risk" aria-pressed="false">{t('Vyzkoušet 20% riziko zdražení','Try 20% risk of a higher price')}</button></div>
<p id="riskText">{t('Tlačítko nastaví 50 % pro úsporu a 20 % pro zdražení o 200 000 Kč. Zbývajících 30 % znamená stejnou cenu.', 'The button sets a 50% chance of saving and 20% of paying CZK 200,000 more. The other 30% keeps the same price.')}</p>
<a href="{ref}f">{t('Proč se nákup může prodražit','Where the costs come from')}</a></section>
<section><small>02 &nbsp; / &nbsp; {t('Před vyhlášením','Before the invitation')}</small>
<h2>{t('Kolik váží podpis?','How much does a signature weigh?')}</h2>
<p>{t('Podle příkladu Univerzity Karlovy. Vítězi při 3 954 411 Kč vychází 96 bodů. Přidejte smyšlenou nabídku se stejnými 50 body za mzdu a ekologii. Za cenu dostane 30 × nejnižší cena / její cena, za každý uznaný doklad s plným hodnocením 4 body.', 'Based on Charles University. The reported winner scores an estimated 96 at CZK 3,954,411. Add a fictional bid with the same 50 for wage and environment. It earns 30 × lowest price / own price and 4 points per perfect accepted reference.')}</p>
{slider('price',t('Roční cena bez DPH','Annual price before VAT'),4000000,5000000,4500000)}
{slider('forms',t('Uznané desítky','Perfect references counted'),0,5,5)}
<div class="steps"><button type="button" id="edge">4 561 904</button><button type="button" id="tie">4 561 905</button></div>
<dl><dt>{t('Za cenu','Price points')}</dt><dd id="mark"></dd>
<dt>{t('Celkem','Total')}</dt><dd id="total"></dd></dl>
<p role="status" class="result" id="score"></p>
<a href="{ref}q">{t('Doklady a pravidlo při shodě','Documents and tie rule')}</a></section>
<p>{t('Částky v Kč. Pravděpodobnosti jsou smyšlené. Výpočet neurčuje, koho vybrat.','Amounts in CZK. Probabilities are invented. The calculation does not determine an award.')}</p></main>
<script>
const el = k => document.getElementById(k), v = k => Number(el(k).value)
const fmt = (n,d=0) => n.toLocaleString('{t('cs-CZ','en-GB')}',{{minimumFractionDigits:d,maximumFractionDigits:d}})
const put = (k,s) => el(k).textContent=s
let risk=0
function waitCase(days,chance,risk){{
  const cash=3000*chance-2000*days-2000*risk
  return [cash,cash-48000,(2000*(days+risk)+48000)/3000]
}}
function bidCase(price,forms){{
  const pricePoints=Math.round(3000*3954411/price)
  return [pricePoints,5000+pricePoints+400*forms]
}}
function waiting(){{
  const days=v('days'), chance=v('chance'), [cash,net,need]=waitCase(days,chance,risk)
  put('daysValue',days)
  put('chanceValue',chance+' %')
  put('cover',fmt(2000*days));put('cash',fmt(cash));put('net',fmt(net))
  document.querySelector('.meter i').style.width=chance+'%'
  const b=document.querySelector('.meter b')
  b.hidden=need>100-risk
  b.style.left='calc('+Math.min(100,need)+'% - 2px)'
  put('threshold','{t('K pokrytí všech nákladů je třeba alespoň ', 'To cover all costs you need at least ')}'+fmt(Math.ceil(need*10)/10,1)+' %.'+
      (b.hidden?' {t('Za těchto podmínek to nelze.', 'Impossible on these assumptions.')}':''))
  el('delay').dataset.win=net>0
  put('delay',(risk?' {t('Riziko zdražení 20 %. ', '20% risk of a higher price. ')}':'{t('Bez rizika zdražení. ', 'No risk of a higher price. ')}')+
      (net===0?'{t('Po ocenění práce nerozhodně.', 'Break-even after staff time.')}':net>0?'{t('Úspora pokryje v průměru i práci.', 'Expected savings cover staff time too.')}':cash>0?'{t('Rozpočet získá, odložená práce má větší hodnotu.', 'The cash gain is smaller than the value of staff time.')}':'{t('Ani v rozpočtu nevychází kladná úspora.', 'Even the expected cash gain is zero or negative.')}'))
}}
function bid(){{
  const [mark,total]=bidCase(v('price'),v('forms'))
  put('priceValue',fmt(v('price')));put('formsValue',v('forms'))
  put('mark',fmt(mark/100,2));put('total',fmt(total/100,2))
  el('score').dataset.win=total>9600
  put('score',total===9600?'{t('Shoda. Vítězí nižší cena původní nabídky.', 'Tie. The original offer wins on lower price.')}':total>9600?'{t('Modelová nabídka vítězí.', 'The fictional challenger wins.')}':'{t('Vede původní nabídka.', 'The original offer leads.')}')
}}
el('risk').onclick=()=>{{risk=risk?0:20;el('chance').max=100-risk;el('chance').value=50;el('risk').setAttribute('aria-pressed',String(!!risk));waiting()}}
for(const k of ['days','chance'])el(k).oninput=waiting
for(const k of ['price','forms'])el(k).oninput=bid
for(const k of ['edge','tie'])el(k).onclick=()=>{{el('forms').value=5;el('price').value=k==='edge'?4561904:4561905;bid()}}
waiting();bid()
</script></html>"""


def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    from itertools import product
    for name in pages:
        p=browser.new_page()
        p.set_content((out/name).read_text())
        for w in (320,375,720,1150):
            p.set_viewport_size(dict(width=w,height=820))
            assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),(name,w)
        def number(k):
            return int(''.join(c for c in p.locator('#'+k).inner_text() if c in '0123456789-'))
        assert (number('cash'),number('net'),number('total'))==(30000,-18000,9636)
        p.locator('#risk').click()
        assert number('net')==-58000
        p.locator('#risk').click()
        p.locator('#edge').click()
        assert number('total')==9601
        p.locator('#tie').click()
        assert number('total')==9600 and p.locator('#score').get_attribute('data-win')=='false'
        p.locator('#forms').press('ArrowLeft')
        assert number('total')==9200
        pairs=list(product(range(0,151,5),range(0,81,5),[0,20]))
        for (d,c,r),(cash,net,threshold) in zip(pairs,p.evaluate('a=>a.map(x=>waitCase(...x))',pairs)):
            assert cash==c*3000-r*2000-d*2000 and cash-net==48000
            assert abs(threshold*3000-48000-(r+d)*2000)<.00001
        bids=list(product([4000000,4500000,4561904,4561905,5000000],range(6)))
        for (price,n),(mark,total) in zip(bids,p.evaluate('a=>a.map(x=>bidCase(...x))',bids)):
            assert mark==(2*3954411*3000+price)//(2*price) and total==5000+mark+400*n
        assert len(PdfReader(BytesIO(p.pdf(prefer_css_page_size=True))).pages)==1
        p.close()
    print('Purchasing exercise verified in both languages, 1,054 waits and 30 challenges each.')
