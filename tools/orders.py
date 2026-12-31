"""A buyer, an applicant and an evaluator look at different records."""
from division import STYLE

pages=('pytlik.html','orders.html')


def render(i):
    def t(c,e):return (c,e)[i]
    lang=t('cs','en')
    root='index.html#s00'+'ce'[i]+'01v1'
    title=t('Co dokládá spis?', 'What does the file prove?')
    def slider(name,caption,value,limit):
        return f'<label for="{name}">{caption}<output for="{name}" id="{name}Value"></output></label><input id="{name}" type="range" min="0" max="{limit}" value="{value}">'
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<style>{STYLE}
button[aria-pressed=true]{{background:#00695d;color:white}}
h1,h2,nav a{{overflow-wrap:anywhere}}nav{{gap:1em}}nav a:last-child{{flex:none}}
.result{{border-left:.42em solid #ecb354}}.result[data-yes="1"]{{border-color:#6ed4be}}
dd{{padding-left:.2em}} .line{{height:.7em;margin:.42em 0;background:#eeeae2;position:relative}}
.line i{{background:#00695d;position:absolute;height:100%}} .line b{{position:absolute;height:1.26em;top:-.28em;width:2px;background:#a64010;left:50%}}
.case{{padding:.72em .95em;background:#f4f3ec;font-family:Georgia,serif;font-size:1.07em}}
@media print{{.case{{padding:0}}.line{{display:none}}#evaluation{{break-before:page}}}}
</style>
<main><nav><a href="{root}">← {t('Pět korun za pytlík','Five crowns a bag')}</a><a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Na poradě dejte první úkol zástupci vedoucího, druhý ekonomovi a třetí hodnotiteli. Který údaj by každému změnil názor?', 'Give the first decision to the deputy director, the second to the economist and the third to the evaluator. What evidence would change each person’s mind?')}</p>
<noscript>{t('Pro výpočty zapněte JavaScript nebo použijte tabulky v textu.','Enable JavaScript for the calculations or use the tables in the paper.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Skutečná smlouva','Real agreement')}</small>
<h2>{t('Kdo platí?', 'Who pays?')}</h2>
<p>{t('Dílna vyvíjí s univerzitou sáček na pečivo. V přehledu přibylo další číslo.', 'A sewing workshop is developing a bread bag with a university. Another record appears.')}</p>
<p class="case">{t('7. února 2025 · S/0007/2025<br>Kupní smlouva · 187 689,60 Kč bez DPH', '7 February 2025 · S/0007/2025<br>Purchase agreement · CZK 187,689.60 before VAT')}</p>
<p>{t('Koho zapíšete jako kupujícího jen z tohoto výpisu?', 'From this extract alone, who would you record as buyer?')}</p>
<div class="steps" id="answers">{''.join(f'<button type="button" aria-pressed="false">{label}</button>' for label in (t('Univerzita','University'),t('Dílna','Workshop'),t('Zatím nevíme','Unknown so far')))}</div>
<p class="result" id="answer" role="status">{t('Nejdřív se rozhodněte. Potom otevřeme první článek.', 'Decide first. Then we will open article one.')}</p>
<a href="{root}b">{t('Přečíst podmínky', 'Read the terms')}</a></section>
<section><small>02 &nbsp; / &nbsp; {t('Model nákupu','Hypothetical purchase')}</small>
<h2>{t('Kolik musí sehnat podnik?', 'How much must the firm find?')}</h2>
<p>{t('Jediná služba, odhad rovný způsobilým výdajům bez DPH. Soukromá firma mimo § 4 odst. 1 až 3, jediná podpora, bez dalších výjimek. Porovnáváme dnešní sazbu a dva budoucí návrhy při stejných pravidlech.', 'One service. Estimate equals eligible cost before VAT. Private firm outside section 4(1)–(3), one source of aid, no other exceptions. Compare the current rate with two future options under unchanged rules.')}</p>
<label for="price">{t('Výdaje','Cost')}<output for="price" id="priceValue"></output></label>
<input id="price" type="range" min="100000" max="2000000" value="900000" step="1">
<div class="steps" id="cases"><button value="750000">750 000</button><button value="750001">750 001</button><button value="900000">900 000</button></div>
<p>{t('Zvolte příspěvek','Choose support')}</p>
<div class="steps" id="rates"><button aria-pressed="true">75 %</button><button aria-pressed="false">50 %</button><button aria-pressed="false">{t('50 % do 250 tisíc', '50% up to 250,000')}</button></div>
<dl><dt>{t('Příspěvek','Grant')}</dt><dd id="grant"></dd><dt>{t('Firmě zbývá','Firm pays')}</dt><dd id="own"></dd></dl>
<p role="status" id="route" class="result"></p>
<p>{t('Ilustrace před zaokrouhlením. Zásady a střet zájmů posuzujte vždy. Nepoužívejte bez kontroly součtu plnění, zdrojů peněz a pravidel k datu výběru.', 'Illustration before rounding. Check principles and conflicts in every case. Verify aggregation, funding sources and rules at selection before acting.')}</p>
<a href="{root}o">{t('Co říkají pravidla','Read the rules')}</a></section>
<section id="evaluation"><small>03 &nbsp; / &nbsp; {t('Smyšlený pokus','Invented trial')}</small>
<h2>{t('Vrátil se odběratel?', 'Did the buyer come back?')}</h2>
<p>{t('Po dvou letech prokázalo opakovaný prodej 30 ze 100 vybraných a 25 ze 100 ostatních. Kolik spisů ještě nemá známý výsledek? U všech zbývajících víme, že odběratel znovu nenakoupil.', 'After two years, 30 of 100 selected firms and 25 of 100 others have verified repeat sales. How many outcomes are still missing? The remaining firms are known to have no repeat sales.')}</p>
{slider('treated',t('Neznámé u vybraných','Unknown among selected'),20,70)}
{slider('other',t('Neznámé u ostatních','Unknown among others'),5,75)}
<div class="steps"><button type="button" id="more">{t('Chybí dvacet na obou stranách','Twenty missing on each side')}</button></div>
<dl><dt>{t('Vybraní','Selected')}</dt><dd id="yes"></dd><dt>{t('Ostatní','Others')}</dt><dd id="no"></dd></dl>
<div class="line" aria-hidden="true"><i></i><b></b></div>
<p role="status" id="effect" class="result"></p>
<p>{t('Značka uprostřed znamená nulový rozdíl. Nejnižší rozdíl dostanete, pokud všichni neznámí uspěli jen ve druhé skupině. Nejvyšší naopak. Tyto meze nezohledňují nejistotu z malého počtu firem.', 'The centre mark is zero. For the lower bound assume every unknown in the second group succeeded and none in the first. Reverse for the upper bound. These bounds leave sampling uncertainty aside.')}</p>
<a href="{root}v">{t('Ověřit výpočet','Check the calculation')}</a></section>
<div class="steps"><button id="reset">{t('Od začátku','Start over')}</button><button onclick="window.print()">{t('Vytisknout výsledek','Print results')}</button></div>
<p><a href="{root}w">{t('Co má podepsat vedoucí','What the director should sign')} →</a></p></main>
<script>
const byId=id=>document.getElementById(id);
const show=(id,text)=>byId(id).textContent=text;
const read=id=>Number(byId(id).value);
const currency=new Intl.NumberFormat('{t('cs-CZ','en-GB')}',{{maximumFractionDigits:2}});
const money=v=>'{t('','CZK ')}'+currency.format(v)+'{t(' Kč','')}';
const buttons=id=>Array.from(byId(id).querySelectorAll('button'));
function mark(id,which){{
 buttons(id).forEach((el,k)=>el.setAttribute('aria-pressed',String(k===which)));
}}
const initial=byId('answer').textContent;
buttons('answers').forEach((el,k)=>el.onclick=()=>{{
 mark('answers',k);
 byId('answer').dataset.yes=Number(k===2);
 show('answer',['{t('Platí druhá strana.','The other party pays.')}','{t('Správný odhad, ve výpisu ale chyběla role.','A good guess, but the roles were missing.')}','{t('Správně, z výpisu to nešlo určit.','Correct. The extract did not say.')}'][k]+
 ' {t('Dílna nakupuje od školy 1 646,4 m² úpletu. Zatím žádný doklad o prodeji sáčku.', 'The workshop buys 1,646.4 square metres of knit from the university. Still no evidence of a sale of bags.')}');
}});
let rate=0;
function update(){{
 const x=read('price'),grant=[x*.75,x*.5,Math.min(x*.5,250000)][rate];
 show('priceValue',money(x));show('grant',money(grant));show('own',money(x-grant));
 byId('own').dataset.value=x-grant;
 const route=x<=750000?0:(rate===0?1:2);
 byId('route').dataset.kind=route;
 show('route',[
 '{t('Bod 2.1.3 a) zahrnuje i přesně 750 tisíc. Při těchto předpokladech není potřeba formální výběr podle pravidel programu.', 'Paragraph 2.1.3(a) includes exactly 750,000. These assumptions allow the programme exemption.')}',
 '{t('Je nutný výběr. Při uzavřené výzvě oslovte nejméně tři způsobilé dodavatele a dejte alespoň deset dnů.', 'Selection is required. For a closed invitation ask at least three capable providers and allow at least ten days.')}',
 '{t('Předem prověřte výjimku podle bodu 2.1.3 b) při nejvýše poloviční podpoře nákupu. Samotná sazba nestačí.', 'Check the exception in 2.1.3(b) for support of at most half the purchase. The rate alone is insufficient.')}'][route]);
 const a=read('treated'),b=read('other'),lo=5-b,hi=5+a;
 show('treatedValue',a);show('otherValue',b);
 show('yes',a?'30–'+(30+a)+' %':'30 %');show('no',b?'25–'+(25+b)+' %':'25 %');
 const line=document.querySelector('.line i');
 line.style.left=(100+lo)/2+'%';line.style.width=(hi-lo)/2+'%';line.style.minWidth='2px';
 byId('effect').dataset.bounds=[lo,hi].join(',');
 show('effect','{t('Rozdíl v procentních bodech','Difference in percentage points')} '+(lo===hi?lo:lo+' {t('až','to')} '+hi)+'. '+(lo<0?
 '{t('Ostatní mohou dopadnout lépe.', 'The other group could do better.')}':lo===0?
 '{t('Výsledky mohou být stejné.', 'The groups could be tied.')}':
 '{t('V tomto vzorku mají vybraní náskok při každém doplnění.', 'The selected firms lead under every completion of this sample.')}'));
}}
buttons('cases').forEach(el=>el.onclick=()=>{{byId('price').value=el.value;update()}});
buttons('rates').forEach((el,k)=>el.onclick=()=>{{rate=k;mark('rates',k);update()}});
document.querySelectorAll('input').forEach(el=>el.oninput=update);
byId('more').onclick=()=>{{byId('treated').value=20;byId('other').value=20;update()}};
byId('reset').onclick=()=>{{
 document.querySelectorAll('input').forEach(el=>el.value=el.defaultValue);
 rate=0;mark('rates',0);mark('answers',-1);show('answer',initial);delete byId('answer').dataset.yes;update();
 byId('answers').querySelector('button').focus();
}};
update();
</script></html>"""


def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    from itertools import product
    for name in pages:
        p=browser.new_page(viewport=dict(width=320,height=820))
        p.set_content((out/name).read_text())
        for j in (1,0,2):
            p.locator('#answers button').nth(j).click()
            assert p.locator('#answer').get_attribute('data-yes')==str(int(j==2))
        for cost,k in product([100000,500000,750000,750001,900000,2000000],range(3)):
            p.evaluate('v=>document.getElementById("price").value=v',cost)
            p.locator('#rates button').nth(k).click()
            assert float(p.locator('#own').get_attribute('data-value'))==[cost/4,cost/2,cost-min(cost/2,250000)][k]
            assert int(p.locator('#route').get_attribute('data-kind'))==(0 if cost<=750000 else 1 if k==0 else 2)
        p.locator('#cases button').nth(1).click()
        assert p.locator('#price').input_value()=='750001'
        p.locator('#more').click()
        assert p.locator('#effect').get_attribute('data-bounds')=='-15,25'
        for a,b in product([0,20,70],[0,5,75]):
            p.evaluate("""([a,b])=>{byId('treated').value=a;byId('other').value=b;update()}""",[a,b])
            assert p.locator('#effect').get_attribute('data-bounds')==f'{5-b},{5+a}'
            assert p.evaluate('document.documentElement.scrollWidth<=320')
        p.locator('#reset').click()
        assert p.locator('#effect').get_attribute('data-bounds')=='0,25'
        assert p.locator('#own').get_attribute('data-value')=='225000'
        p.locator('#answers button').nth(2).click()
        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(pdf.pages)==2
        p.close()
    print('Checked two languages, three contract choices, grant amounts, selection rules, missing outcomes and print.')
