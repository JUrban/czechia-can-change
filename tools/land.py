"""Score and cash constraints in the fictional regional exercise."""
from division import STYLE
pages = ('mez.html','strip.html')

def render(i):
    def t(c,e):return (c,e)[i]
    ref='index.html#s00'+'ce'[i]+'07p1'
    title=t('Komu dáte poslední peníze?', 'Who gets the last grant?')
    def slider(key,label,n,x):
        return f'<label for="{key}">{label} <output id="o{key}" for="{key}"></output></label><input id="{key}" type="range" min="0" max="{n}" value="{x}">'
    return f"""<!doctype html><html lang="{t('cs','en')}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}</style>
<main><nav><a href="{ref}">← {t('Komu patří mez?','Who owns the strip?')}</a>
<a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Váš region může podpořit právě jeden ze dvou stejně drahých projektů. Předpokládejte, že oba splnily ostatní podmínky. Obec má také zaplatit fakturu ještě před převodem podpory. Jde o dvě samostatná cvičení.','Your region can fund just one of two equally costly projects. Assume all other conditions hold. A town also faces an invoice before reimbursement. Work through the two exercises separately.')}</p>
<noscript>{t('Výpočet vyžaduje JavaScript. Příklady najdete v textu.','Enable JavaScript for the calculations or see the worked examples in the paper.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Komise','Committee')}</small>
<h2>{t('Může šest bodů prohrát?', 'Can six points lose?')}</h2>
<p>{t('Soupeř má 3 + 1 + 1. K postupu potřebujete pět bodů a v každém sloupci aspoň jeden. Měňte hodnocení, pokud se změní důkazy.','The other bid has 3 + 1 + 1. You need five points and at least one in each column. Change the marks as the evidence changes.')}</p>
{slider('quality',t('Kvalita','Quality'),3,2)}
{slider('site',t('Místo a návaznost','Site and continuity'),3,2)}
{slider('kind',t('Předmět podpory','Type of work'),3,1)}
<div class="steps">{''.join(f'<button type="button" value="{v}">{k}</button>' for k,v in zip('ABCD',['211','221','311','303']))}</div>
<p class="result" aria-live="polite" id="mark"></p>
<p>{t('Při rovnosti rozhoduje předseda. Vysvětlete, proč dáváte přednost jednomu účinku, a zvažte nejsilnější důkaz pro druhou žádost.','The chair breaks a tie. Give the reason for preferring one effect and consider the strongest evidence for the other bid.')}</p>
<a href="{ref}m">{t('Příklady podle pravidel výzvy','Examples under the call rules')}</a></section>
<section><small>02 &nbsp; / &nbsp; {t('Obec · tisíce Kč','Town · CZK thousands')}</small>
<h2>{t('Kdy chybí nejvíc?', 'When is the shortfall largest?')}</h2>
<p>{t('Faktura na 180 je splatná před proplacením. Zkuste i plnou podporu a zamítnutí. Úrok vynechte.','The invoice for 180 falls due before payment. Try full reimbursement and refusal. Ignore interest.')}</p>
{slider('reserve',t('Volné peníze obce','Available reserve'),180,20)}
{slider('paid',t('Pozdější převod','Later transfer'),180,165)}
<dl aria-live="polite"><dt>{t('Chybí při splatnosti','Shortfall when due')}</dt><dd id="peak"></dd>
<dt>{t('Výdaj obce po proplacení','Net cost to the town')}</dt><dd id="net"></dd>
<dt>{t('Chybí i po využití rezervy','Still unfunded after reserve')}</dt><dd id="end"></dd></dl>
<a href="{ref}o">{t('Co ověřit před objednávkou','Before placing the order')}</a> · <a href="{pages[i][:-4]}pdf">PDF</a></section>
<footer>{t('Smyšlené příklady. Výpočty probíhají v prohlížeči.', 'Fictional bids. The calculation runs in your browser.')}</footer></main>
<script>{SCRIPT}</script></html>"""

SCRIPT="""
const at=id=>document.getElementById(id);
const cs=document.documentElement.lang==='cs';
const scores=['quality','site','kind'];
function refresh(){
  const [a,b,c,r,p]=scores.concat(['reserve','paid']).map(id=>{
    const v=at(id).valueAsNumber;
    at('o'+id).textContent=v;
    return v;
  });
  const sum=a+b+c;
  const rank=Math.min(a,b,c)<1?0:sum<5?1:sum===5?2:3;
  at('mark').dataset.rank=rank;
  at('mark').textContent=sum+' / 9 · '+(cs?
    ['Nula brání postupu.','Chybí body do pěti.','Shoda. Rozhodne předseda.','Vaše žádost vede.']:
    ['A zero blocks the bid.','Below five points.','Tie. The chair decides.','Your bid leads.'])[rank];
  at('peak').textContent=180-r;
  at('net').textContent=180-p;
  at('end').textContent=Math.max(0,180-r-p);
}
document.querySelectorAll('input').forEach(el=>el.oninput=refresh);
document.querySelectorAll('button').forEach(el=>el.onclick=()=>{
  scores.forEach((id,j)=>at(id).value=el.value[j]);
  refresh();
});
refresh();
"""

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
        for key,rank in zip(['211','221','311','303'],[1,2,2,0]):
            p.locator(f'button[value="{key}"]').click()
            assert p.locator('#mark').get_attribute('data-rank')==str(rank)
        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(pdf.pages)==1 and '160' in pdf.pages[0].extract_text(),name
        for triple in product(range(4),repeat=3):
            n=sum(triple)
            got=p.evaluate("""a=>{scores.forEach((key,i)=>at(key).value=a[i]);refresh();return +at('mark').dataset.rank}""",triple)
            assert got==(0 if 0 in triple else 1 if n<5 else 2 if n==5 else 3)
        values=p.evaluate("""()=>[0,20,90,180].flatMap(r=>Array.from({length:181},(_,v)=>{
          at('reserve').value=r;at('paid').value=v;refresh();
          return ['peak','net','end'].map(k=>+at(k).textContent);
        }))""")
        for (r,v),got in zip(product((0,20,90,180),range(181)),values):
            assert got==[180-r,180-v,max(180-r-v,0)]
        p.close()
    print('Each language passed all 64 score triples, 724 payment cases and a print check.')
