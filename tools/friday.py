"""A tabletop exercise for the first night after leaving prison."""
from division import STYLE

pages=('patek.html','friday.html')


def render(i):
    def t(c,e):return (c,e)[i]
    lang=t('cs','en')
    root='index.html#s00'+'ce'[i]+'04r1'
    title=t('Kdo pomůže v pátek?', 'Who can help on Friday?')
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
<style>{STYLE}
nav{{gap:1em}}nav a:last-child{{flex:none}}a,h1,h2,button{{overflow-wrap:anywhere}}
button[aria-pressed=true]{{background:#00695d;color:white}}
h2{{margin-bottom:.65em}}.result{{border-left:.42em solid #ecb354}}small{{font-size:.84rem}}
.clock{{display:flex;justify-content:space-between;font-size:.81em;font-variant-numeric:tabular-nums}}
.line{{height:.95rem;background:#efede4;margin:.48rem 0;position:relative}}
.line i{{background:#00695d;position:absolute;inset:0 auto 0 0}}
#axis i{{width:33.333%;background:repeating-linear-gradient(45deg,#155968,#155968 4px,#98cfc3 4px,#98cfc3 7px)}}
#axis b{{background:#00695d;position:absolute;inset:0 0 0 95.83333%}}
#axis span{{position:absolute;top:-.24rem;height:1.43rem;width:4px;background:#a64010;transform:translateX(-50%)}}
#roles{{margin-top:1.4rem}}.print{{display:none}}.source{{font-size:.93em}}
@media print{{#roster{{break-before:page}}.line,.clock{{display:none}}.print{{display:block}}
main{{font-size:12pt}}.result{{border:0}}.print p{{padding:1.6em 0;border-bottom:1px solid #6b7479}}}}
</style>
<main><nav><a href="{root}">← {t('V pátek po soudu','Friday after court')}</a><a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Porada nad smyšleným případem v Brně. Ženě po propuštění z věznice se vybil telefon. Domů se nemůže bezpečně vrátit. Nejde o aktuální přehled služeb. S cvičným případem nikam nevolejte.', 'A fictional case for a staff meeting in Brno. A woman has just left prison. Her phone is dead and it is unsafe to go home. This exercise cannot give current service information. Never call about a fictional case.')}</p>
<noscript>{t('K výpočtům je třeba JavaScript. Příklady jsou i v textu.','Enable JavaScript for the calculations or use the worked cases in the paper.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Pracovník obce','Municipal worker')}</small>
<h2>{t('Co ještě stihne?', 'What can she still reach?')}</h2>
<label for="time">{t('Příchod na Křenovou', 'Arrival on Křenová')} <output id="hour" for="time"></output></label>
<input id="time" type="range" min="480" max="1200" step="15" value="870">
<div aria-hidden="true"><div class="line" id="axis"><i></i><b></b><span id="pin"></span></div>
<div class="clock"><span>08:00</span><span>12:00</span><span>16:00</span><span>20:00</span></div></div>
<p class="steps" id="times"><button value="675">11:15</button><button value="870">14:30</button><button value="1170">19:30</button></p>
<dl aria-live="polite">
<dt>{t('Do poledne podle příznivějšího údaje','Until noon on the more generous reading')}</dt><dd id="noon"></dd>
<dt>{t('Do začátku provozu noclehárny v 19.30','Until the night shelter opens at 19:30')}</dt><dd id="wait"></dd>
</dl>
<p class="result" id="route" role="status"></p>
<p>{t('Na webu města najdete pro pátek jak 8–12, tak zavřeno. Úřad práce na druhé adrese u nepojistných dávek páteční úřední hodiny neuvádí. Žádat lze i na dálku. Kde získá pomoc bez telefonu?', 'City guidance says both 08:00–12:00 and closed Friday. At a different address, the Labour Office lists no Friday public hours for non-insurance benefits. Remote applications exist. Where can she get help without a phone?')}</p>
<h2 id="roles">{t('Co jste zjistili?', 'What have you established?')}</h2>
<div class="steps" id="choices">{''.join(f'<button aria-pressed="false">{label}</button>' for label in (t('Telefonický odkaz','Phone referral'),t('Přijetí na lůžko','Bed accepted'),t('Chybí bezpečné místo','No safe option')))}</div>
<p class="result" role="status"><b id="choice"></b> <span id="action"></span></p>
<p>{t('Pomoc je dobrovolná. Neprozrazujte adresu a neodkládejte propuštění. Krizová pomoc má křesla a vlastní podmínky.', 'Assistance is voluntary. Protect the address and never delay release. The crisis service has chairs and separate admission criteria.')}</p>
<p class="source"><a href="{root}g">{t('Dvě adresy','Two addresses')}</a> · <a href="{root}l">{t('Pravidla přijetí','Admission rules')}</a> · <a href="{root}v">{t('Scénář porady','Meeting plan')}</a></p>
<div class="print"><p>{t('Kdo může ještě dnes nabídnout jinou možnost a uhradit cestu?', 'Who can offer an alternative today and cover the fare?')}</p></div>
</section>
<section id="roster"><small>02 &nbsp; / &nbsp; {t('Vedoucí služby','Service manager')}</small>
<h2>{t('Kolik míst zbývá v pátek?', 'How many beds are free on Friday?')}</h2>
<p>{t('Noclehárna na Masné vykázala za rok 2025 průměrně 42,8 uživatele a využití 85,5 %. Zkuste obojí zachovat. Vymysleli jsme 15 610 noclehů při 50 lůžkách po 365 nocí. Počet každou noc musí být celý.', 'Masná reported 42.8 users on average and 85.5% utilisation in 2025. Try keeping both figures. We invented 15,610 stays with 50 beds for 365 nights. Every night needs a whole number of people.')}</p>
<label for="beds">{t('Obsazeno každý pátek','Occupied each Friday')} <output id="count" for="beds"></output></label>
<input id="beds" type="range" min="0" max="50" value="50">
<div class="steps" id="patterns"><button value="0">{t('Prázdno','Empty')}</button><button value="43">43</button><button value="50">{t('Plno','Full')}</button></div>
<dl aria-live="polite">
<dt>{t('Noclehy za 52 pátků','Stays on 52 Fridays')}</dt><dd id="part"></dd>
<dt>{t('Noclehy za 313 ostatních nocí','Stays on 313 other nights')}</dt><dd id="other"></dd>
<dt>{t('Celkem noclehů','Total stays')}</dt><dd>{t('15 610','15,610')}</dd></dl>
<p>{t('Podíl obsazených lůžek v pátek','Beds used on Fridays')} <strong id="rate"></strong></p><div class="line" aria-hidden="true"><i id="bar"></i></div>
<p>{t('Podíl obsazených lůžek v jiné dny','Beds used on other nights')} <strong id="rest"></strong></p><div class="line" aria-hidden="true"><i id="restbar"></i></div>
<div class="result" role="status">{t('Jeden možný rozpis ostatních nocí','One possible allocation on the other nights')}<br><b id="split"></b></div>
<p>{t('Devět z padesáti lůžek je pro ženy. I při devíti volných místech mohou být všechna ženská obsazena. Ověřte vhodná místa a odmítnutí na konkrétní směně.', 'Nine of the fifty beds are for women. Even with nine places free, every bed for women could be occupied. Check suitable places and refusals on the actual shift.')}</p>
<p class="source"><a href="{root}m">{t('Výpočet','Calculation')}</a> · <a href="{root}n">{t('Opravy v roce 2024','2024 repairs')}</a> · <a href="{root}w">{t('Co rozhodnout','Decision')}</a></p>
<div class="print"><p>{t('Jak rozlišíte chybějící spoj od chybějícího místa?', 'How would you distinguish a missed bus from a shortage of places?')}</p>
<p>{t('Kdo zkontroluje i ostatní odmítnuté a kdy?', 'Who will check other refusals and when?')}</p></div>
</section>
<div class="steps"><button onclick="window.print()">{t('Vytisknout oba listy','Print both sheets')}</button></div></main>
<script>
const at=id=>document.getElementById(id);
const show=(id,s)=>at(id).textContent=s;
const number=n=>n.toLocaleString('{t('cs-CZ','en-GB')}');
const pad=n=>String(n).padStart(2,'0');
const choices=[...at('choices').children];
function choose(i){{
 choices.forEach((el,k)=>el.setAttribute('aria-pressed',String(i===k)));
 show('choice',choices[i].textContent+'.');
 show('action',[
 '{t('Přijetí se sjednává osobně. Kdo zůstane k zastižení, když v 19.30 nebude volné vhodné místo?', 'Admission requires agreement in person. Who stays available if no suitable bed is free at 19:30?')}',
 '{t('Předpokládejte, že večer obě strany na místě souhlasily. Víme také, zda tu žena přespala? Jak to zákonně ověřit?', 'Suppose both sides agreed at the shelter that evening. Did she stay overnight? How can that lawfully be checked?')}',
 '{t('Kdo zajistí okamžitou pomoc při ohrožení života či zdraví? Kdo smí zaplatit cestu jinam?', 'Who arranges immediate help if life or health is at risk? Who can pay for a journey elsewhere?')}'
 ][i]);
}}
function update(){{
 const v=+at('time').value;
 const clock=pad(Math.floor(v/60))+':'+pad(v%60);
 at('time').setAttribute('aria-valuetext',clock);show('hour',clock);
 at('pin').style.left=((v-480)/720*100)+'%';
 show('noon',Math.max(0,720-v)+' min');show('wait',Math.max(0,1170-v)+' min');
 show('route',v<720?'{t('Nejdřív ověřte, zda dnes někdo přijímá příchozí.', 'First check whether anyone is taking walk-ins today.')}':v<1170?
 '{t('I podle příznivějšího údaje je už zavřeno. Kde lze v bezpečí počkat?', 'Even the longer listed window has ended. Where can she wait safely?')}':
 '{t('Začala provozní doba. Je volné vhodné lůžko a stihne tam dojít?', 'Opening time has arrived. Is a suitable bed available and can she get there in time?')}');
 const beds=+at('beds').value, left=15610-52*beds, q=Math.floor(left/313), r=left%313;
 show('count',beds+' / 50');show('part',number(52*beds));show('other',number(left));
 for(const [label,bar,pct] of [['rate','bar',beds*2],['rest','restbar',left/15650*100]]){{
    show(label,pct.toFixed(1).replace('.', '{t(',','.')}')+' %');at(bar).style.width=pct+'%';
 }}
 show('split',(313-r)+' × '+q+(r?' + '+r+' × '+(q+1):'')+' = '+number(left));
}}
for(const [group,slider] of [['times','time'],['patterns','beds']]){{
 at(slider).oninput=update;
 for(const el of at(group).children)el.onclick=()=>{{at(slider).value=el.value;update()}};
}}
choices.forEach((el,i)=>el.onclick=()=>choose(i));
choose(0);update();
</script></html>"""
def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    for name in pages:
        p=browser.new_page(viewport=dict(width=320,height=820))
        p.set_content((out/name).read_text())
        for j in (1,2,0):
            p.locator('#choices button').nth(j).click()
            assert p.locator('#choice').text_content()==p.locator('[aria-pressed=true]').text_content()+'.'
            assert p.evaluate('document.documentElement.scrollWidth<=320')
        for x,t in enumerate([675,870,1170]):
            p.locator('#times button').nth(x).click()
            assert int(p.locator('#time').input_value())==t
        for t,noon,wait in p.evaluate("""()=>Array.from({length:49},(_,j)=>{
            at('time').value=480+15*j;update();
            return [+at('time').value,parseInt(at('noon').textContent),parseInt(at('wait').textContent)]})"""):
            assert (noon,wait)==(max(0,720-t),max(0,1170-t))
        for beds,allocation in enumerate(p.evaluate("""()=>Array.from({length:51},(_,j)=>{
            at('beds').value=j;update();return at('split').textContent})""")):
            pairs,total=allocation.split(' = ')
            counts=[[int(v) for v in pair.split(' × ')] for pair in pairs.split(' + ')]
            assert sum(n for n,v in counts)==313 and all(0<=v<=50 for n,v in counts)
            assert sum(n*v for n,v in counts)==int(''.join(c for c in total if c.isdigit()))==15610-beds*52
        for j,width in enumerate([320,375,1100]):
            p.set_viewport_size(dict(width=width,height=820))
            p.locator('#patterns button').nth(j).click()
            assert int(p.locator('#beds').input_value())==[0,43,50][j]
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(pdf.pages)==2 and '20:00' in pdf.pages[0].extract_text() and '313' in pdf.pages[1].extract_text()
        p.close()
    print('Friday exercise checked in both languages for 49 arrivals, 51 rosters, three responses and two print sheets.')
