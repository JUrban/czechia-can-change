"""Two counterexamples for the committee hearing in After the vote."""

pages = ('podil.html', 'share.html')


def render(i):
    lang = ('cs','en')[i]
    ref = 'index.html#s00' + ('c','e')[i] + '03d1'
    def t(czech, english):
        return (czech,english)[i]
    def presets(target, values):
        return ''.join(f'<button type="button" data-control="{target}" value="{value}">{label}</button>'
                       for value,label in values)
    title = t('Co můžete slíbit?', 'What can you promise?')
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · {t('Po hlasování','After the vote')}</title>
<style>{STYLE}</style>
<main><nav><a href="{ref}">← {t('Po hlasování', 'After the vote')}</a>
<a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Předsedkyně výboru chce vědět, zda budou obce i firmy po změně v lepší situaci. Zkuste najít příklad, kdy byste jí museli odpověď opravit.', 'The committee chair wants to tell towns and businesses they will be better off. Find a case in each exercise that would make you change her speech.')}</p>
<noscript>{t('Pro výpočty zapněte JavaScript. Příklady najdete i v kapitole.', 'Enable JavaScript for live calculations or use the worked examples in the paper.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Modelové slyšení · mil. Kč','Fictional hearing · CZK millions')}</small>
<h2>{t('Víc procent z menší částky','A bigger share of a smaller sum')}</h2>
<p>{t('Obce dostávaly čtvrtinu z 1 000, tedy 250. Výnos daně klesá na 900. Další sleva jej sníží až o 40. Senát navrhl zvýšení podílu obcí z 25 na 28 %.', 'Towns used to receive a quarter of 1,000, or 250. A tax change cuts the yield to 900. A credit can reduce it by up to 40 more. The Senate proposes raising the towns’ share from 25% to 28%.')}</p>
<label for="credit">{t('Dodatečný náklad slevy','Extra cost of the credit')} <output id="c" for="credit"></output></label>
<input id="credit" type="range" min="0" max="40" step="0.1" value="40">
<div class="steps">{presets("credit",[(0,"0"),(7,"7"),(8,"8"),(40,"40")])}</div>
<div aria-live="polite" aria-atomic="true">
<dl>
<dt>{t('K rozdělení','Yield to split')}</dt><dd id="yield"></dd>
<dt>{t('Obce při 25 %','Towns at 25%')}</dt><dd id="low"></dd>
<dt>{t('Obce při 28 %','Towns at 28%')}</dt><dd id="high"></dd>
<dt>{t('Stát při 72 %','State at 72%')}</dt><dd id="state"></dd>
<dt>{t('Obce proti původním 250','Towns compared with 250')}</dt><dd id="diff"></dd>
</dl>
<p class="result" id="town"></p></div>
<p>{t('Podíl 28 % zajistí obcím 250 jen při výnosu alespoň 892,86 po zaokrouhlení. Dalších 20 na spotřební dani by dostal jen stát. Kdo doloží, kolik domácností slevu skutečně využije?', 'The 28% share preserves 250 only if the yield reaches about 892.86. An extra 20 of consumption tax would go entirely to the state. Who can establish how many households will actually use the credit?')}</p>
<a href="{ref}o">{t('Poznámky pro komisi', 'Panel notes')}</a></section>
<section><small>02 &nbsp; / &nbsp; {t('Nizozemsko · eura','Netherlands · euros')}</small>
<h2>{t('Vyšší sazba, nižší daň?', 'A higher rate, a smaller bill?')}</h2>
<p>{t('Tři zákony upravily daň z příjmů firem pro týž rok 2021. Do uvedené hranice platí 15 %. Vyšší sazba se uplatní pouze nad ní. Použijte stejný zisk bez dalších úprav.', 'Three laws set corporate tax for the same year, 2021. The first band pays 15%. Only the excess attracts the higher rate. Hold taxable profit fixed and ignore other adjustments.')}</p>
<label for="profit">{t('Zdanitelný zisk', 'Taxable profit')} <output id="p" for="profit"></output></label>
<input id="profit" type="range" min="0" max="500000" step="1000" value="220000">
<div class="steps">{presets("profit",[(0,"0"),(220000,"220 000"),(300000,"300 000"),(400000,"400 000")])}</div>
<div aria-live="polite" aria-atomic="true">
<table><tr><th>{t('Zákon','Law')}</th><th>{t('Hranice','Limit')}</th><th>{t('Nad ní','Above')}</th><th>{t('Daň','Bill')}</th></tr>
<tr><th>2018</th><td>200 000</td><td>{t('20,5 %','20.5%')}</td><td id="first"></td></tr>
<tr><th>2019</th><td>200 000</td><td>{t('21,7 %','21.7%')}</td><td id="second"></td></tr>
<tr><th>2020</th><td>245 000</td><td>{t('25 %','25%')}</td><td id="last"></td></tr></table>
<p class="result">{t('Poslední zákon proti prvnímu', 'Final law against first')} &nbsp; <strong id="delta"></strong><br><span id="firm"></span></p></div>
<p>{t('Použila se jen poslední tabulka. Zeptejte se i zaměstnavatele bez zdanitelného zisku, jak by mu nižší sazba dnes pomohla.', 'Only the last schedule applied. Ask an employer with no taxable profit what immediate help a lower rate would offer.')}</p>
<a href="{ref}h">{t('Zákony a vyhodnocení CPB', 'Laws and CPB evaluation')}</a></section>
<footer><a href="https://github.com/JUrban/czechia-can-change/tree/main/research/tax-amendment">{t('Prameny a kontrola výpočtů', 'Records and calculation checks')}</a>
<p>{t('Výukový příklad. Výpočty probíhají v prohlížeči.', 'Teaching exercise. Calculations run locally in your browser.')}</p></footer>
</main><script>{SCRIPT}</script></html>"""

STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f4f3ec;color:#102d43;font:1.04rem/1.5 system-ui,sans-serif}
main{max-width:45rem;margin:auto;padding:1rem}
nav{display:flex;justify-content:space-between}
a,small,output{color:#00695d;font-weight:650;text-underline-offset:.18em}
a:focus-visible,button:focus-visible,input:focus-visible{outline:3px solid #bd501e;outline-offset:3px}
h1,h2{font-family:Georgia,serif;line-height:1.08;margin:.42em 0}
h1{font-size:clamp(2rem,7vw,3rem)}h2{font-size:1.7rem}
small{letter-spacing:.04em}
section{background:white;padding:clamp(.85rem,3vw,1.8rem);margin:1em 0;border-top:.33rem solid #00695d}
label{font-weight:bold;display:flex;justify-content:space-between;gap:.45rem;flex-wrap:wrap}
input{display:block;width:100%;margin:0;accent-color:#00695d;min-height:44px}
.steps{display:flex;gap:.5rem;flex-wrap:wrap}
button{color:#102d43;background:#e1f3eb;border:1px solid #b9d1c9;border-radius:.28em;padding:0 .55em;font:inherit;min-height:44px;min-width:44px;cursor:pointer}
dl{display:grid;grid-template-columns:1fr auto;column-gap:1rem}
dd,td,output,strong{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;margin:0}
dt,dd,td,th{padding:.32em 0;border-bottom:1px solid #ccd7d3}
dt:last-of-type,dd:last-of-type{font-weight:bold}
table{width:100%;border-collapse:collapse;margin:1rem 0}
th{text-align:left}th+th{text-align:right}
.result{padding:.8rem 1rem;margin:.9rem 0;background:#102d43;color:white}
@media(max-width:440px){main{padding:.6rem}td,th,button{font-size:.89rem}button{padding:0 .38em}.steps{gap:.3em}}
@page{size:A4;margin:13mm}
@media print{body{font-size:10pt;background:white;line-height:1.29}main{max-width:none;padding:0}
section{padding:.45em 0;border-top:1pt solid #102d43;break-inside:avoid}
input,nav,.steps{display:none}h1{font-size:18pt}h2{font-size:14pt}
p,table,dl,.result{margin:.46em 0}.result{padding:.3em 0;color:#102d43;background:none;font-weight:bold}
dt,dd,td,th{padding:.11em 0}}
"""

SCRIPT = """
const at = id => document.getElementById(id);
const cs = document.documentElement.lang === 'cs';
const local = (czech,english) => cs ? czech : english;
const fmt = new Intl.NumberFormat(cs ? 'cs-CZ' : 'en-GB',{maximumFractionDigits:3});
function write(id,value,signed=false) {
  at(id).textContent = (signed && value > 0 ? '+' : '') + fmt.format(value);
}
function revise() {
  // Thousandths of a million. Retain the sign at the two ticks flanking break-even.
  const credit = Math.round(at('credit').valueAsNumber * 10);
  const base = 9000 - credit;
  write('c',credit/10);
  write('yield',base/10);
  write('low',base*25/1000);
  write('high',base*28/1000);
  write('state',base*72/1000);
  write('diff',(base*28-250000)/1000,true);
  at('town').textContent = base*28 < 250000
    ? local('Ani 28 % obcím nestačí na původní částku.','Even 28% leaves the towns short.')
    : local('Při tomto nákladu obce na původní částku dosáhnou.','At this cost the towns recover at least the old amount.');
  const p = at('profit').valueAsNumber;
  const bill = (limit,rate) => (Math.min(p,limit)*150 + Math.max(0,p-limit)*rate)/1000;
  const a = bill(200000,205), b = bill(200000,217), c = bill(245000,250);
  write('p',p);
  write('first',a);
  write('second',b);
  write('last',c);
  write('delta',c-a,true);
  at('firm').textContent = p<=200000
    ? local('Celý zisk spadá vždy do prvního pásma.','All profit falls in the first band in each schedule.')
    : c===a ? local('Širší první pásmo přesně vyrovná vyšší sazbu.','The wider first band exactly offsets the higher rate.')
    : c<a ? local('Rozšíření prvního pásma převáží. Firma platí méně.','The wider first band wins out. This firm pays less.')
    : local('Vyšší sazba převáží. Firma platí více.','The higher rate wins out. This firm pays more.');
}
for (const el of document.querySelectorAll('input')) el.addEventListener('input',revise);
for (const btn of document.querySelectorAll('button')) btn.addEventListener('click',()=>{
  at(btn.dataset.control).value = btn.value;
  revise();
});
revise();
"""


def check(browser, out):
    from io import BytesIO
    from pypdf import PdfReader
    for name in pages:
        page = browser.new_page()
        page.set_content((out/name).read_text())
        for width in (320,375,720,1150):
            page.set_viewport_size(dict(width=width,height=820))
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (name,width)
        for v in (0,300000,400000,220000):
            page.locator(f'button[value="{v}"][data-control="profit"]').click()
            assert int(page.locator('#profit').input_value()) == v
        sheet = PdfReader(BytesIO(page.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(sheet.pages)==1 and '220' in sheet.pages[0].extract_text(), name
        values = page.evaluate(r"""() => {
          const run=(id,n,scale,cols) => Array.from({length:n},(_,k)=>{
            const slider=document.getElementById(id);
            slider.value=k*scale;
            slider.dispatchEvent(new Event('input'));
            return cols.map(x=>Number(document.getElementById(x).textContent.replace(/[\s\u00a0]/g,'').replace(/,/g, document.documentElement.lang==='cs'?'.':'')));
          });
          return [run('credit',401,.1,['c','yield','low','high','state','diff']),run('profit',501,1000,['p','first','second','last','delta'])];
        }""")
        for k,r in enumerate(values[0]):
            assert [round(v*1000) for v in r]==[100*k,900000-100*k,225000-25*k,
                252000-28*k,648000-72*k,2000-28*k], (name,k,r)
        for k,r in enumerate(values[1]):
            a,b,c = 150*k+55*max(k-200,0),150*k+67*max(k-200,0),150*k+100*max(k-245,0)
            assert r==[1000*k,a,b,c,c-a], (name,k,r)
        page.close()
    print('Hearing examples checked in both languages at every slider position and in print.')
