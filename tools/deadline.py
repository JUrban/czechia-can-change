"""A bilingual five-part rehearsal drawn directly from the two print papers."""
from lxml import html
from division import STYLE

pages = ('lhuta.html','deadline.html')
minutes = (5,8,7,7,8)


def render(i,parts):
    def t(czech,english):
        return (czech,english)[i]
    lang=t('cs','en')
    key='00'+t('c','e')+'04j1'
    title=t('Máme počkat?', 'Should we wait?')
    ref='index.html#s'+key
    blocks=[]
    for suffix in 'nop':
        _,_,_,heading,body=next(row for row in parts if row[0]==key+suffix)
        if suffix=='p':
            blocks.append([heading,''])
        for el in html.fragment_fromstring(body,create_parent='div'):
            if el.tag=='h2':
                blocks.append([el.text_content().split(' · ',1)[1],''])
            elif blocks and (suffix!='o' or len(blocks)>2):
                for anchor in el.xpath('.//a'):
                    if 'cite' in anchor.get('class',''):
                        anchor.set('href','index.html'+anchor.get('href'))
                    else:
                        anchor.drop_tag()
                blocks[-1][1]+=html.tostring(el,encoding='unicode')
    assert len(blocks)==5 and sum(minutes)==35
    cards=''
    for j,(heading,copy) in enumerate(blocks):
        tag=t('Kolo','Round')+' '+str(j+1)+' / 4' if j<4 else t('Rozbor','Discussion')
        cards+=f"""<section data-min="{minutes[j]}" {'hidden' if j else ''}>
<small>{tag} &nbsp; · &nbsp; {minutes[j]} min</small>
<h2 tabindex="-1">{heading}</h2>{copy}</section>"""
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · 35 min</title>
<style>{STYLE}{CSS}</style></head>
<body><main><nav><a href="{ref}">← {t('Kapitola','Paper')}</a><a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p class="intro">{t('Smyšlený případ na 35 minut. Jeden člověk vede program v TA ČR, druhý grantové oddělení univerzity. Pozorovatel postupně odkrývá čtyři kola a zapisuje, kdy a proč se odpovědi změnily.', 'A fictional case for 35 minutes. One person heads a programme at the Czech Technology Agency. Another leads grant support at the university. The observer reveals four rounds and records when and why answers change.')}</p>
<noscript><a href="{ref}n">{t('Projděte celé zadání v textu.','Open the full exercise in the paper.')}</a></noscript>
<div class="steps clock"><span id="timer" role="timer" aria-label="{t('Zbývá','Time remaining')}">05:00</span>
<button id="play">{t('Spustit čas','Start timer')}</button>
<button id="reset">{t('Vrátit čas','Reset timer')}</button></div>
<div class="track" aria-hidden="true"><div id="bar"></div></div>
{cards}
<div class="steps controls"><button id="prev" disabled>← {t('Zpět','Back')}</button>
<button id="next">{t('Další kolo','Next round')} →</button></div>
<footer><button id="print">{t('Vytisknout tuto část','Print this part')}</button>
<a href="{ref}q">{t('Jak postup vyzkoušet na pracovišti','Try this at work')}</a></footer>
<p class="hint">{t('Čas je orientační. Další část otevírá pozorovatel. Pracujte s původním zadáním a poznámkami na papíře. Skutečné lhůty ověřte s právníkem.', 'The timer is optional. Only the observer should advance the case. Keep earlier instructions and notes on paper. For actual deadlines consult a lawyer.')}</p>
</main><script>{SCRIPT}</script></body></html>"""


CSS="""
nav,footer,.steps{flex-wrap:wrap;gap:.65rem}
footer{display:flex;justify-content:space-between;align-items:center;margin-top:1.55em}
.clock{align-items:center;justify-content:flex-end}
#timer{margin-right:auto;line-height:1;font-size:1.85em;font-weight:700;font-variant-numeric:tabular-nums}
#timer.expired{color:#ae3a19}
.track{margin-top:1em;background:#d9e3dd}
#bar{height:.34em;background:#007268;width:20%}
section{margin-top:0;border:0}
section p:last-child{margin-bottom:0}
blockquote{border-left:.24rem solid #007268;padding:.4em 1em;margin:1.25em 0;background:#edf8f4}
blockquote p{margin:.5em 0}
a.cite{font-size:.77em}
h2:focus{outline:none}
.controls{justify-content:space-between}
#next{background:#102d43;color:white;padding-inline:1.3em}
button:disabled{opacity:.55;cursor:default}
button:hover:enabled{border-color:#00695d}
footer button{background:transparent}
.hint{font-size:.87em;color:#46605f}
@media(max-width:385px){.clock{gap:.42rem}#timer{font-size:1.43rem}footer{margin-top:1rem}}
@media print{footer,.track,.hint,.steps{display:none}section{border-top:1pt solid #102d43}
h2{font-size:16pt}body{font-size:12pt;line-height:1.46}}
"""


SCRIPT="""
const cards=Array.from(document.querySelectorAll('section'));
const cs=document.documentElement.lang==='cs', t=(c,e)=>cs?c:e;
const id=x=>document.getElementById(x);
let stage=0, until=0, tick=null;
const remaining=cards.map(s=>Number(s.dataset.min)*60000);
function showTime(){
  const s=Math.ceil(remaining[stage]/1000);
  const two=x=>String(x).padStart(2,'0');
  id('timer').textContent=two(Math.floor(s/60))+':'+two(s%60);
  id('timer').classList.toggle('expired',!s);
  id('play').disabled=!s;
  id('play').textContent=tick===null?t('Spustit čas','Start timer'):t('Pozastavit','Pause');
}
function pause(){
  if(tick!==null){ clearInterval(tick); tick=null; remaining[stage]=Math.max(0,until-Date.now()); }
  showTime();
}
function update(){
  remaining[stage]=Math.max(0,until-Date.now());
  if(!remaining[stage])pause(); else showTime();
}
id('play').onclick=()=>{
  if(tick!==null){pause();return;}
  until=Date.now()+remaining[stage];
  tick=setInterval(update,200);
  showTime();
};
id('reset').onclick=()=>{
  pause();
  remaining[stage]=Number(cards[stage].dataset.min)*60000;
  showTime();
};
function reveal(n){
  pause();
  cards[stage].hidden=true;
  stage=n;
  cards[stage].hidden=false;
  id('prev').disabled=!stage;
  id('next').textContent=(n===3?(cards[4].dataset.action || t('Rozbor pro pozorovatele','Observer notes')):n===4?t('Nové cvičení','New session'):t('Další kolo','Next round'))+' →';
  id('bar').style.width=20*(n+1)+'%';
  showTime();
  document.dispatchEvent(new CustomEvent("roundchange",{detail:stage}));
  cards[stage].querySelector('h2').focus({preventScroll:true});
  document.querySelector('.clock').scrollIntoView({block:'start'});
}
id('prev').onclick=()=>reveal(stage-1);
id('next').onclick=()=>{
  if(stage===4){pause(); cards.forEach((s,i)=>remaining[i]=Number(s.dataset.min)*60000);}
  reveal((stage+1)%cards.length);
};
id('print').onclick=()=>{pause();window.print();};
"""
def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    for name in pages:
        page=browser.new_page()
        page.set_content((out/name).read_text())
        for width in (320,390,950):
            page.set_viewport_size(dict(width=width,height=820))
            assert page.locator('#prev').is_disabled()
            for j,limit in enumerate(minutes):
                assert page.locator('#timer').inner_text()==f'0{limit}:00'
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(name,width,j)
                assert page.evaluate('cards.map(c=>!c.hidden)')==[i==j for i in range(5)]
                if width==320:
                    pdf=PdfReader(BytesIO(page.pdf(prefer_css_page_size=True,print_background=True)))
                    assert len(pdf.pages)==1,(name,j)
                    text=''.join(pdf.pages[0].extract_text().split())
                    assert ('29.' in text or '29June' in text)==(j==4),(name,j)
                if width==390 and j==1:
                    page.locator('#play').click()
                    page.evaluate('until=Date.now()-1; update()')
                    assert page.locator('#timer').inner_text()=='00:00'
                    assert page.locator('#play').is_disabled()
                    page.locator('#prev').click()
                    page.locator('#next').click()
                    assert page.locator('#timer').inner_text()=='00:00'
                    page.locator('#reset').click()
                    assert page.locator('#timer').inner_text()=='08:00'
                page.locator('#next').click()
        page.close()
    print('Grant rehearsal, each round, timing controls and five separate printouts checked in both languages.')
