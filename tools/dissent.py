"""One hour with two versions of an appraisal and independent reasons to consider."""
from lxml import html
from division import STYLE
from deadline import CSS as CLOCK_CSS, SCRIPT as CLOCK

pages=('hodnoceni.html','rating.html')
minutes=(8,12,15,10,15)

def render(i,parts):
    def t(c,e):
        return (c,e)[i]
    lang=t('cs','en')
    key='00'+t('c','e')+'04b1'
    ref='index.html#s'+key
    book={row[0]:row[3:] for row in parts}
    title,opening=book[key+'o']
    intro=html.fragment_fromstring(opening,create_parent='div')[0].text_content()
    blocks=[]
    for suffix in 'opqr':
        heading,body=book[key+suffix]
        if suffix=='r':
            blocks.append([heading,''])
        take=suffix=='r'
        for node in html.fragment_fromstring(body,create_parent='div'):
            if node.tag=='h2':
                blocks.append([node.text_content().split(' · ',1)[1],''])
                take=True
            elif take:
                for a in node.xpath('.//a'):
                    a.set('href','index.html'+a.get('href'))
                blocks[-1][1]+=html.tostring(node,encoding='unicode')
    assert len(blocks)==6 and sum(minutes)==60
    branches=''
    for letter,(heading,body) in zip('AB',blocks[3:5]):
        branches+=f'<div hidden id="case{letter}"><h3>{letter} · {heading}</h3>{body}</div>'
    choose=t('Vedoucí vybere jeden podklad. Druhý odkryje až při výměně zadání.','The facilitator selects one file. Show the other only when exchanging cases.')
    options=f"""<p class="hint">{choose}</p><div class="steps options">
<button id="a" aria-pressed="false">{t('Varianta A','Case A')}</button>
<button id="b" aria-pressed="false">{t('Varianta B','Case B')}</button></div>{branches}"""
    blocks[3:5]=[[book[key+'q'][0],options]]
    cards=''
    for j,(heading,body) in enumerate(blocks):
        tag=t('Kolo','Round')+' '+str(j+1)+' / 4' if j<4 else t('Rozbor','Discussion')
        cards+=f"""<section data-min="{minutes[j]}" data-action="{tag}" {'hidden' if j else ''}>
<small>{tag} &nbsp; · &nbsp; {minutes[j]} min</small><h2 tabindex="-1">{heading}</h2>{body}</section>"""
    sliders=''
    for n,label,initial in [('quality',t('Kvalita','Quality'),3),('pace',t('Množství a tempo','Volume and pace'),3),('staff',t('Vedení lidí','Managing staff'),1)]:
        sliders+=f"""<label for="{n}">{label} · {60 if n=='staff' else 20}% <output for="{n}" id="{n}Mark">{initial}</output></label>
<input id="{n}" type="range" min="0" max="4" step="1" value="{initial}">"""
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · 60 min</title>
<style>{STYLE}{CLOCK_CSS}{CSS}</style></head>
<body><main><nav><a href="{ref}">← {t('Kapitola','Paper')}</a><a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p class="intro">{intro}</p>
<noscript><a href="{ref}o">{t('Otevřít celé zadání','Read the complete exercise')}</a></noscript>
<div class="steps clock"><span id="timer" role="timer" aria-label="{t('Zbývá','Time remaining')}">08:00</span>
<button id="play">{t('Spustit čas','Start timer')}</button>
<button id="reset">{t('Vrátit čas','Reset timer')}</button></div>
<div class="track" aria-hidden="true"><div id="bar"></div></div>
{cards}
<div class="steps controls"><button id="prev" disabled>← {t('Zpět','Back')}</button>
<button id="next">{t('Další kolo','Next round')} →</button></div>
<footer><button id="print">{t('Vytisknout tuto část','Print this part')}</button>
<a href="{ref}s">{t('Co ověřit v úřadu','What to check in the office')}</a></footer>
<p class="hint">{t('Čas je orientační. Další kolo otevře vedoucí. Odpovědi pište na papír. V rozboru lze měnit známky.', 'Timing is optional. The facilitator advances the case. Write answers on paper. Change marks in the discussion.')}</p>
<aside id="model" hidden>
<h2>{t('Kdy záleží na jediném bodu?','When does one point matter?')}</h2>
<p>{t('Srovnejte obě verze. Pak zkuste vlastní hodnoty. Model pro vrchní ředitelku sekce ministerstva podle přechodného pravidla.','Compare the drafts, then try different marks. This illustration uses the transitional rules for a ministry section director.')}</p>
<div class="steps"><button id="first">{t('První verze','First draft')}</button>
<button id="second">{t('Druhá verze','Second draft')}</button></div>
{sliders}
<div class="result" aria-live="polite" aria-atomic="true">
<p id="sum"></p><b id="overall"></b>
<p id="reason"></p>
</div>
<p>{t('Možný důvod není příkazem k odvolání. Jiné důvody a pravidla pro skončení pracovního poměru model neřeší. Před skutečným rozhodnutím ověřte předpisy k danému dni.', 'A possible ground does not compel removal. The model omits other grounds and termination of employment. Check the rules on the relevant date before any live decision.')}</p>
<a href="{ref}a">{t('Výpočet a prameny','Calculation and sources')} →</a>
</aside>
</main><script>{CLOCK}{SCRIPT}</script></body></html>"""

CSS="""
[hidden]{display:none!important}
th,td{font-variant-numeric:tabular-nums;white-space:normal;overflow-wrap:anywhere}
th:first-child,td:first-child{text-align:left}
th+th,td+td{padding-left:.24rem;text-align:right}
td strong,table strong{white-space:normal}
button[aria-pressed=true]{background:#00695d;color:white}
h3{margin-top:1.6em}
aside{padding:1.25rem;background:white;border-top:4px solid #00695d}
aside label{margin-top:1.2em}
aside .result{font-variant-numeric:tabular-nums}
aside b{font-size:1.25rem}
#sum{font-size:.94rem}
@media print{aside,.intro{display:none!important}section{font-size:11.5pt;line-height:1.36}h1{font-size:16pt}}
"""

SCRIPT="""
let branch=null;
function choose(letter){
  branch=letter;
  for(const name of ['A','B']){
    id(name.toLowerCase()).setAttribute('aria-pressed',String(name===letter));
    id('case'+name).hidden=name!==letter;
  }
  id('next').disabled=id('print').disabled=stage===3 && !branch;
}
id('a').onclick=()=>choose('A');
id('b').onclick=()=>choose('B');
const bands=t(['Nevyhovující','Dostačující','Dobré','Velmi dobré','Vynikající'],
              ['Unsatisfactory','Sufficient','Good','Very good','Excellent']);
const marks=['quality','pace','staff'];
function showResult(){
  const [q,p,m]=marks.map(name=>{
    id(name+'Mark').value=id(name).value;
    return Number(id(name).value);
  });
  const units=2*q+2*p+6*m;
  const band=[5,15,25,35].filter(bound=>units>=bound).length;
  const f=n=>(n/10).toFixed(1).replace('.',cs?',':'.');
  id('sum').textContent=[2*q,2*p,6*m].map(f).join(' + ')+' = '+f(units);
  id('overall').textContent=bands[band];
  const a=band<2, b=m<2;
  id('reason').textContent=t('§ 37 odst. 1 písm. d) · ','§37(1)(d) · ')+
    (a&&b?t('Obě možnosti. Celkový výsledek i vedení lidí.','Both grounds. Overall result and managing staff.'):
    a?t('Pouze celkový výsledek.','Overall result only.'):
    b?t('Pouze vedení lidí.','Managing staff only.'):
    t('Žádný z obou důvodů.','Neither appraisal ground.'));
}
function preset(mark){
  id('quality').value=id('pace').value=3;
  id('staff').value=mark;
  showResult();
}
marks.forEach(n=>id(n).oninput=showResult);
id('first').onclick=()=>preset(2);
id('second').onclick=()=>preset(1);
document.addEventListener('roundchange',e=>{
  if(e.detail===0){branch=null; preset(1);}
  choose(branch);
  id('model').hidden=e.detail!==4;
});
preset(1);
if(location.hash==='#model'){
  reveal(4);
  id('model').setAttribute('tabindex','-1');
  id('model').focus();
  id('model').scrollIntoView();
}
"""


def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    from itertools import product
    for language,name in enumerate(pages):
        p=browser.new_page()
        p.set_content((out/name).read_text())
        for width in (320,390,950):
            p.set_viewport_size(dict(width=width,height=820))
            for stage,limit in enumerate(minutes):
                assert p.locator('#timer').inner_text()==f'{limit:02d}:00'
                assert p.locator('#model').is_visible()==(stage==4)
                assert p.evaluate('cards.map(c=>!c.hidden)')==[s==stage for s in range(5)]
                if stage==3:
                    assert p.locator('#next').is_disabled() and p.locator('#print').is_disabled()
                for version in ('A','B') if stage==3 else ('',):
                    if version:
                        p.locator('#'+version.lower()).click()
                        assert p.locator('#case'+version).is_visible()
                        assert p.locator('#case'+('A' if version=='B' else 'B')).is_hidden()
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,width,stage)
                    if width==320:
                        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
                        assert len(pdf.pages)==1,(name,stage)
                        text=''.join(pdf.pages[0].extract_text().split())
                        assert ('2,4' in text or '2.4' in text)==(stage==4)
                        assert ('Dvědřívější' in text or 'Twoearlier' in text)==(version=='A')
                        assert ('Jedinávýtka' in text or 'Asingle' in text)==(version=='B')
                if width==390 and stage==2:
                    p.click('#play')
                    p.evaluate('until=Date.now()-1; update()')
                    assert p.inner_text('#timer')=='00:00' and p.locator('#play').is_disabled()
                    p.click('#reset')
                    assert p.inner_text('#timer')=='15:00'
                if stage==4 and width==320:
                    for idx,token in [('first',('2,4','2.4')),('second',('1,8','1.8'))]:
                        p.click('#'+idx)
                        assert p.inner_text('#sum').endswith(token[language])
                    trial=p.evaluate("""() => {
                      let data=[];
                      for(let i=0;i<125;i++){
                        let values=[Math.floor(i/25), Math.floor(i/5)%5, i%5];
                        marks.forEach((key,j)=>id(key).value=values[j]);
                        id('staff').dispatchEvent(new Event('input'));
                        data.push([id('sum').textContent.split(' = ')[1],id('overall').textContent,id('reason').textContent]);
                      }
                      return data;
                    }""")
                    for (q,v,m),(s,band,cause) in zip(product(range(5),repeat=3),trial,strict=True):
                        n=2*(q+v+3*m)
                        assert round(float(s.replace(',','.'))*10)==n
                        levels=[['Nevyhovující','Dostačující','Dobré','Velmi dobré','Vynikající'],['Unsatisfactory','Sufficient','Good','Very good','Excellent']]
                        assert band==levels[language][(n+5)//10]
                        reasons=[['Žádný','Pouze vedení','Pouze celkový','Obě možnosti'],['Neither','Managing staff only','Overall result only','Both grounds']]
                        assert reasons[language][2*(n<15)+(m<2)] in cause
                p.click('#next')
            assert p.locator('#prev').is_disabled() and p.locator('#a').get_attribute('aria-pressed')=='false'
        p.close()
        p=browser.new_page()
        p.evaluate("location.hash='model'")
        p.set_content((out/name).read_text())
        assert p.locator('#model').is_visible() and p.locator('#staff').input_value()=='1'
        p.close()
    print('Two appraisal exercises, 12 handouts, independent ground tests and all 250 combinations verified.')
