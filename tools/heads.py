"""Weekly cover at one illustrative Czech municipal basic school."""
from division import STYLE

pages=('paty-tyden.html','week-five.html')


def render(i):
    def t(c,e): return (c,e)[i]
    ref='index.html#s00'+'ce'[i]+'09r1'
    title=t('Kdo učí pátý týden?', 'Who teaches in week five?')
    def slider(name,label,low,high,start):
        return f'<label for="{name}">{label} <output id="o{name}" for="{name}">{start}</output></label><input id="{name}" type="range" min="{low}" max="{high}" value="{start}">'
    return f"""<!doctype html><html lang="{t('cs','en')}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}
h1,dt,th{{overflow-wrap:anywhere}}nav{{gap:.7em}}nav a:last-child{{flex:none}}
button[aria-pressed=true]{{background:#00695d;color:white}}
table{{table-layout:fixed}}th,td{{padding:.42em .18em}}td{{font-size:1.04em}}
thead th{{vertical-align:bottom}}tbody th{{font-weight:500}}th:first-child{{width:28%}}
#gap{{border-left:.42em solid #ecb354}}#gap[data-open="0"]{{border-color:#65c7ad}}
@media print{{th,td{{padding:.16em .18em}}}}
</style><main><nav><a href="{ref}">← {t('Případ školy','School case')}</a>
<a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('V modelové ZŠ s 12 jednotkami chybí ředitel se sedmi hodinami výuky. Zvolte, kdo převezme celé vedení. Jak dlouho stačí stejný rozvrh?', 'At a model Czech basic school with 12 units, the principal who teaches seven lessons is absent. Choose who takes full charge. How long can the same timetable last?')}</p>
<noscript>{t('Zapněte JavaScript nebo použijte tabulku v textu.','Enable JavaScript or use the table in the paper.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Plné zastoupení bez jmenování','Full cover without appointment')}</small>
<h2 id="role"></h2>
<div class="steps"><button type="button" value="22">{t('Učitel · 22 hodin','Teacher · 22 lessons')}</button>
<button type="button" value="11">{t('Zástupkyně · 11 hodin','Deputy · 11 lessons')}</button></div>
<p>{t('Zástupkyně už má snížení o 11 hodin týdně. Ve čtyřech prvních týdnech se rozsah výuky zastupující osoby nemění. Od pátého týdne klesá na sedm.', 'The sole deputy already has an eleven-lesson weekly reduction. The person in charge keeps their original load for four weeks. From week five it falls to seven.')}</p>
{slider('weeks',t('Týdny bez přerušení','Consecutive weeks'),1,16,8)}
{slider('people',t('Další lidé na výuku','Other teachers available'),0,8,5)}
<table><thead><tr><th scope="col">{t('Týdny','Weeks')}</th><th scope="col">{t('Učí za týden','Lead teaches per week')}</th><th scope="col">{t('Pokrýt týdně','Cover per week')}</th><th scope="col">{t('Pokrýt celkem','Total cover')}</th></tr></thead>
<tbody id="plan"></tbody></table>
<p class="result" aria-live="polite" id="gap"></p>
<p>{t('Všichni mají plný úvazek a stálý rozvrh. Bez dosavadních hodin navíc lze každému nařídit nejvýše čtyři týdně. Další vyžadují dohodu. Prověřte předměty, souběh, dozor a odpočinek.', 'All staff work full-time on identical weekly schedules with no existing extra lessons. At most four extra lessons per person per week can be ordered. More require agreement. Check subjects, clashes, supervision and rest.')}</p>
<a href="{ref}d">{t('Proč sedm nestačí','Why seven may fall short')}</a></section>
<section><small>02 &nbsp; / &nbsp; {t('Pokud se pokryjí všechny hodiny navíc','If all extra lessons are covered')}</small>
<h2>{t('Kolik za výuku navíc?','What would teaching cover cost?')}</h2>
{slider('pay',t('Průměrný hodinový výdělek v Kč','Average hourly earnings in CZK'),200,900,350)}
<dl aria-live="polite" aria-atomic="true"><dt>{t('Hodin navíc celkem','Extra lessons in total')}</dt><dd id="total"></dd>
<dt>{t('Nejméně lidí ve špičce bez dohod navíc','Minimum people at peak without further agreements')}</dt><dd id="need"></dd>
<dt>{t('Příplatky za výuku v Kč','Teaching supplements in CZK')}</dt><dd id="cost"></dd></dl>
<p>{t('Dvojnásobek výdělku za každou skutečně odučenou hodinu s nárokem podle § 132. Předpokládáme stejný výdělek u všech. Zvlášť posuďte příplatek za vedení, odvody a případné náhrady.', 'Twice earnings for each lesson actually taught and qualifying under §132. Assumes equal earnings. Check leadership allowance, employer contributions and other compensation separately.')}</p>
<a href="{ref}c">{t('Pravomoc a plat','Authority and pay')}</a> · <a href="{ref}e">{t('Lhůty','Timing')}</a> · <a href="{pages[i][:-4]}pdf">PDF</a></section>
<footer>{t('Výpočet probíhá v prohlížeči. Model nenahrazuje posouzení smluv a rozvrhu.', 'Runs locally. Obtain a review of actual contracts and timetables.')}</footer></main>
<script>{SCRIPT}</script></html>"""
SCRIPT="""
const el = id => document.getElementById(id);
const cs = document.documentElement.lang === 'cs';
const num = n => n.toLocaleString(cs?'cs-CZ':'en-GB');
const buttons = [...document.querySelectorAll('button')];
function slider(id){
    const value = Number(el(id).value);
    el('o'+id).value = num(value);
    return value;
}
function update(load){
    const weeks=slider('weeks'), people=slider('people'), pay=slider('pay');
    const before=Math.min(weeks,4), after=weeks-before;
    const total=before*7+after*load, peak=after?load:7;
    const gap=Math.max(0,peak-4*people);
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(Number(b.value)===load)));
    el('role').textContent=buttons.find(b=>Number(b.value)===load).textContent;
    function row(start,end,own,needed){
        const span=start===end?start:start+'–'+end;
        return '<tr><th scope="row">'+span+'</th><td>'+own+'</td><td>'+needed+'</td><td>'+needed*(end-start+1)+'</td></tr>';
    }
    el('plan').innerHTML=row(1,before,load,7)+(after?row(5,weeks,7,load):'');
    el('gap').dataset.open=gap;
    el('gap').textContent=gap ?
        (cs?'Ve špičce chybí týdně '+gap+' h. První nedostatek v týdnu č. '+(people<2?1:5)+'.':
        'Shortfall at peak of '+gap+' per week. First gap in week '+(people<2?1:5)+'.'):
        (cs?'Početně hodiny vycházejí. Ověřte konkrétní rozvrh.':'Enough weekly capacity on paper. Check the actual timetable.');
    el('need').textContent=Math.ceil(peak/4);
    el('total').textContent=num(total);
    el('cost').textContent=num(2*pay*total);
}
let current=22;
buttons.forEach(b=>b.addEventListener('click',()=>update(current=Number(b.value))));
document.addEventListener('input',()=>update(current));
update(current);
"""


def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    from math import ceil
    for name in pages:
        p=browser.new_page()
        p.set_content((out/name).read_text())
        for w in (320,375,720,1150):
            p.set_viewport_size(dict(width=w,height=820))
            assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),(name,w)
        for load,total in [(11,72),(22,116)]:
            p.locator(f'button[value="{load}"]').click()
            assert p.locator('#total').inner_text()==str(total)
            results=p.evaluate(r"""load=>{
               const data=[];
               for(let w=1;w<=16;w++)for(let n=0;n<=8;n++)for(const pay of [200,350,900]){
                 el('weeks').value=w;el('people').value=n;el('pay').value=pay;update(load);
                 const read=id=>Number(el(id).textContent.replace(/\D/g,''));
                 data.push([w,n,pay,read('total'),read('cost'),read('need'),Number(el('gap').dataset.open),
                     [...el('plan').rows].reduce((a,r)=>a+Number(r.cells[3].textContent),0)]);
               }
               ['weeks','people','pay'].forEach(id=>el(id).value=el(id).defaultValue);
               update(load);return data;
            }""",load)
            assert len(results)==432
            for w,n,pay,*row in results:
                demand=[7+load-(load if week<=4 else 7) for week in range(1,w+1)]
                assert row==[sum(demand),2*sum(demand)*pay,ceil(max(demand)/4),max(0,max(demand)-4*n),sum(demand)]
        p.locator('#weeks').focus()
        p.keyboard.press('Home')
        assert p.locator('#total').inner_text()=='7'
        p.keyboard.press('End')
        assert p.locator('#total').inner_text()=='292'
        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(pdf.pages)==1 and '292' in pdf.pages[0].extract_text(),name
        p.close()
    print('Checked 864 school cover scenarios per language, keyboard, mobile and print.')
