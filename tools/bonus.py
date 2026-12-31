"""Stress test for the colorectal component of the VZP PLUS model addendum."""
from division import STYLE

pages = ('odmena.html','bonus.html')


def render(i):
    def t(czech,english):
        return (czech,english)[i]
    ref = 'index.html#s00' + ('c','e')[i] + '06f1'
    title = t("Co změní deset žen navíc?", "What difference do ten women make?")
    return f"""<!doctype html><html lang="{t('cs','en')}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · VZP PLUS 2026</title>
<style>{STYLE}
.steps{{margin:.7rem 0 1rem}}
article{{margin-top:1rem}}
label.opt{{display:grid;grid-template-columns:1.35rem 1fr;align-items:center;font-weight:500;min-height:44px}}
input[type=checkbox]{{height:1.25rem;min-height:0}}
.opt:has(input:disabled),.inactive{{color:#586771}}
.line{{display:grid;grid-template-columns:1fr auto;gap:.22em .55em;margin:.65em 0;align-items:end}}
.track{{grid-column:span 2;background:#e8e9e3;height:.66em}}
.track div{{height:100%;background:#246287}}
#bbar{{background:#007965}}
.result{{display:flex;justify-content:space-between;flex-wrap:wrap;gap:.3em}}
.result strong{{font-size:1.22em}}
@media print{{.opt:has(input:not(:checked)){{display:none}}label.opt{{display:block;min-height:0}}
.track{{print-color-adjust:exact}}}}
</style>
<main><nav><a href="{ref}i">← {t('Kdo se ozve pacientce?', 'Who calls the patient?')}</a>
<a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('V ambulantní gynekologii je registrováno 1 000 žen, které splňují věkové a další podmínky. Kolik přinese změna z 590 na 600 započtených žen? Zkuste dvě různé výchozí hodnoty.', 'A gynaecology practice has 1,000 eligible women. What happens to its screening bonus if 600 women qualify this year instead of 590? Try two different starting points.')}</p>
<noscript>{t('Pro výpočty zapněte JavaScript nebo použijte tabulku v kapitole.', 'Enable JavaScript for calculations or use the table in the paper.')}</noscript>
<section><small>VZP PLUS 2026 &nbsp; / &nbsp; {t('Článek V.3 · model', 'Article V.3 · model')}</small>
<div class="steps"><button data-preset="49">{t('Z 49 %','From 49%')}</button>
<button data-preset="55">{t('Z 55 %','From 55%')}</button>
<button data-preset="new">{t('Nová smlouva','New contract')}</button></div>
<div id="base"><label for="prior">{t('Minulý rok','Last year')}<output id="prev" for="prior"></output></label>
<input id="prior" type="range" min="0" max="100" step="1" value="49"></div>
<label for="current">{t('Letos před změnou','This year before the change')}<output id="now" for="current"></output></label>
<input id="current" type="range" min="0" max="99" step="1" value="59">
<label class="opt"><input type="checkbox" id="new"><span>{t('Základní smlouva je účinná od 1. 1. 2026 nebo později.', 'The underlying contract took effect on or after 1 January 2026.')}</span></label>
<label class="opt"><input type="checkbox" id="cap"><span>{t('Zkusit návrh pro příští smlouvu. Odměna za zlepšení nejvýše 40 Kč na osobu.', 'Test a future contract with a CZK 40 limit per person for improvement.')}</span></label>
<article aria-live="polite" aria-atomic="true">
<div class="line"><span id="a"></span><strong id="asum"></strong><div aria-hidden="true" class="track"><div id="abar"></div></div></div>
<div class="line"><span id="b"></span><strong id="bsum"></strong><div aria-hidden="true" class="track"><div id="bbar"></div></div></div>
<div class="result"><span>{t('Rozdíl za deset žen', 'Change for ten more women')}</span><strong id="diff"></strong></div>
<p id="rule"></p><p id="reason"></p>
</article></section>
<h2>{t('Co byste chtěli vidět před podpisem?', 'What would you ask for before signing?')}</h2>
<p>{t('Požádejte VZP o vlastní přepočet a o ustanovení, které případnému poklesu brání. Jde o výklad vzoru pro kolorektální screening při splnění všech ostatních podmínek. Podepsaná smlouva nebo závazný strop mohou výsledek změnit. Skutečné vyúčtování neznáme.', 'Ask VZP to reproduce the calculation and name any provision that prevents a fall. The model reads the colorectal component of a specimen assuming all other conditions are met. Signed terms or a binding ceiling could change the result. We have no actual settlement.')}</p>
<p>{t('I pozitivní test se už započetl. Které zprávy budete potřebovat, abyste věděli, co se stalo dál?', 'A positive test already counts. Which reports would you need to know what happened next?')}</p>
<a href="https://plus.vzp.cz/prilohy/1771242035-vzor-gyn-2026.pdf#page=5">{t('Vzor VZP, str. 5', 'VZP specimen, p. 5')}</a> ·
<a href="{ref}h">{t('Podmínky a příklady', 'Assumptions and examples')}</a></main>
<script>{SCRIPT}</script></html>"""
SCRIPT = """
const at = id => document.getElementById(id);
const cs = document.documentElement.lang === 'cs';
const t = (c,e) => cs ? c : e;
const fmt = new Intl.NumberFormat(cs ? 'cs-CZ' : 'en-GB');
const crowns = n => fmt.format(n)+t(' Kč',' CZK');
const pct = n => n+t(' %','%');
function payment(p,x,fresh,cap) {
  if (x >= (fresh ? 30 : 60)) return 40000;
  if (fresh || x < p+5) return 0;
  const amount = (x-p)*5000;
  return cap ? Math.min(amount,40000) : amount;
}
function update() {
  const x = at('current').valueAsNumber, p = at('prior').valueAsNumber;
  const fresh = at('new').checked, cap = at('cap').checked && !fresh;
  at('cap').disabled = at('prior').disabled = fresh;
  if(fresh) at('cap').checked=false;
  at('base').classList.toggle('inactive',fresh);
  at('prev').textContent = fresh ? '—' : pct(p);
  at('now').textContent = pct(x);
  const a = payment(p,x,fresh,cap), b = payment(p,x+1,fresh,cap);
  const draw = (id,n,total) => {
    at(id).textContent = pct(n)+' · '+fmt.format(n*10)+t(' žen',' women');
    at(id+'sum').textContent = crowns(total);
    at(id+'bar').style.width = 100*total/Math.max(a,b,40000)+'%';
  };
  draw('a',x,a);
  draw('b',x+1,b);
  at('diff').textContent = (b>a ? '+' : '')+crowns(b-a);
  at('rule').textContent = fresh
    ? t('Od 30 % náleží 40 Kč na osobu. Za zlepšení se neplatí.', 'At 30% or above, pay CZK 40 per person. There is no improvement payment.')
    : t('Od 60 % náleží 40 Kč na osobu. Pod touto hranicí se při zlepšení alespoň o pět procentních bodů počítá 5 Kč na osobu za každý bod zlepšení.', 'At 60% or above, pay CZK 40 per person. Below 60%, a gain of at least five percentage points earns CZK 5 per person for every point gained.');
  at('reason').textContent = cap
    ? t('Zkušební strop zabrání poklesu. Ubral by ale některým ordinacím peníze už pod hranicí. Vyčíslete to předem.', 'The proposed cap prevents a fall. It also cuts some payments below the threshold. Cost that change before adoption.')
    : b<a ? t('Pevná sazba nahradila vyšší částku za zlepšení. Ve vzoru v článku V.3 jsme výslovný strop nenašli.', 'The flat rate replaced a larger improvement payment. We found no explicit ceiling in article V.3.')
    : t('Částka se násobí počtem všech 1 000 oprávněných registrací.', 'Apply the rate to all 1,000 eligible registrations.');
}
document.querySelectorAll('input').forEach(el => el.addEventListener('input',update));
document.querySelectorAll('button').forEach(el => el.addEventListener('click',()=>{
  const v=el.dataset.preset;
  at('new').checked=v==='new';
  at('cap').checked=false;
  at('prior').value=v==='new' ? 49 : v;
  at('current').value=v==='new' ? 29 : 59;
  update();
}));
update();
"""


def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    from runpy import run_path
    rate = run_path("research/clinical-return/check.py")['rate']
    for name in pages:
        page=browser.new_page()
        page.set_content((out/name).read_text())
        for width in (320,375,720,1150):
            page.set_viewport_size(dict(width=width,height=820))
            for val,delta in [('new',40000),('55',40000),('49',-10000)]:
                page.locator(f'button[data-preset="{val}"]').click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(name,width)
                assert delta==page.evaluate(r"Number(at('diff').textContent.replace(/[^\d+-]/g,''))")
                assert page.locator('#cap').is_disabled()==(val=='new')
            page.locator('#cap').check()
            assert page.locator('#diff').inner_text().startswith('0 ')
        pdf=PdfReader(BytesIO(page.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(pdf.pages)==1 and '590' in pdf.pages[0].extract_text(),name
        for fresh,cap in [(False,False),(False,True),(True,False)]:
            observed=page.evaluate("""([fresh,cap]) => Array.from({length:101},(_,p) =>
                Array.from({length:101},(_,x) => payment(p,x,fresh,cap)))""",[fresh,cap])
            for p,row in enumerate(observed):
                assert row==[1000*rate(p,x,fresh,cap) for x in range(101)],(name,p,fresh,cap)
        page.close()
    print('Screening incentive exercise verified against three calculations at every whole percentage point in both languages.')
