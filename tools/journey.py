"""Fictional duty handover. No personal data, marks, clocks or remote calls."""
from lxml import html
from division import STYLE

pages = ('cesta.html', 'journey.html')


def render(i, parts):
    def t(czech, english):
        return (czech, english)[i]
    lang = t('cs','en')
    key = '00'+t('c','e')+'10t1'
    ref = 'index.html#s'+key
    chapter = next(p[4] for p in parts if p[0]==key+'p')
    prompt = html.fragment_fromstring(chapter, create_parent='div').xpath('string(./blockquote/p)').strip()
    stages = [
        ('call', t('Matka žádá o termín','A mother asks for an appointment'),
         prompt,
         t('Každý sám napište první tři věty odpovědi. Co se změní v den narozenin? Jak ověříte, zda stačí rezervace? Co bude dítě potřebovat na druhou cestu?',
           'Write the first three sentences of your answer independently. What changes on the birthday? How will you check whether booking is enough? What will the child need for the second trip?')),
        ('urgent', t('Změnil se důvod cesty','The reason for travel changes'),
         t('Volám znovu. Potřebujeme do Česka ze zdravotních důvodů co nejdřív. Dítěti bude za tři týdny rok. Stále se chceme vrátit do Británie.',
           'I’m calling back. We need to travel to Czechia for medical reasons as soon as possible. Our child turns one in three weeks. We still need to get back to Britain.'),
         t('Nováček má dvě minuty na předání. Kolegyně neviděla odpověď na první hovor. Komu zavolá ihned? Co jí chybí k posouzení dokladů? Co ze své původní odpovědi zachová?',
           'The newcomer has two minutes to pass the work on. The colleague has not seen the first answer. Whom will they call immediately? What do they need to check about documents? Which parts of the original advice stand?')),
        ('reply', t('Praha uznala stížnost','Prague upholds a complaint'),
         t('Mám odpověď z ministerstva. Dali mi za pravdu. Můžu si přijet pro průkaz ještě dnes?',
           'The ministry has replied. They agreed with me. Can I come and collect the travel document today?'),
         t('Vedoucí vybere jeden záznam. Ukažte jej až po první odpovědi. Řekněte, co ověříte, koho požádáte o rozhodnutí a kdo se rodině ozve.',
           'The supervisor selects one record. Reveal it only after the first answer. Explain what you will check, whose decision you need and who will contact the family.')),
    ]
    records = [
        (t('A · Doručení','A · Delivery'), t('Ve spisu je doklad o doručení matce. Předání konzulátu zatím nedoloženo.',
                                            'The file confirms delivery to the mother. There is no evidence yet of delivery to the consulate.'),
         t('Ověřte další cesty předání, bezpečně zajistěte spojení s oprávněným příjemcem a ověřte převzetí. Chybějící záznam ještě nedokazuje, že pokyn nedošel.',
           'Check other channels, reach the authorised recipient securely and confirm receipt. A missing record alone does not establish that the instruction failed to arrive.')),
        (t('B · Stanovisko','B · Opinion'), t('Úřad obdržel stanovisko inspekce k dřívějšímu postupu. Nenašli jste rozhodnutí ve věci.',
                                              'The office received an inspector’s opinion about the earlier procedure. You have found no decision on the merits.'),
         t('Ověřte, jaký úkon kdo může provést a zda už ho provedl. Zajistěte neodkladnou právní pomoc službě. Hlídejte poučení a běžící lhůty.',
           'Check who can act, how and whether they already did so. Secure immediate legal support for the duty officer. Check remedies and running deadlines.')),
        (t('C · Nový údaj','C · New fact'), t('Po doručení pokynu se v podkladech objevil rozpor o tom, kdo může dítě zastupovat.',
                                              'After the instruction arrived, conflicting information emerged about who may represent the child.'),
         t('Zapojte ihned oprávněného pracovníka a ochranu dítěte podle situace. Ověřte zdroj rozporu a co lze bezpečně sdělit. Současně zajistěte naléhavou pomoc.',
           'Involve an authorised officer immediately and child protection as appropriate. Verify the source of the discrepancy and what can be disclosed safely. Keep urgent help moving.')),
    ]
    labels = [t('Termín','Booking'), t('Naléhavost','Urgency'), t('Stížnost','Complaint'), t('Rozbor','Review')]
    controls = ''.join(f'<button data-page="{n}" type="button">{n+1} · {s}</button>' for n,s in enumerate(labels))
    choices = ''.join(f'<button data-record="{n}" type="button">{label}</button>' for n,(label,_,_) in enumerate(records))
    facts = ''.join(f'<blockquote class="record" hidden><b>{label}</b><br>{fact}</blockquote>' for label,fact,_ in records)
    keynotes = ''.join(f'<p><b>{label}</b><br>{note}</p>' for label,_,note in records)
    cards = ''
    for n,(slug,heading,quote,task) in enumerate(stages):
        cards += f"""<section id="{slug}" {'' if n==0 else 'hidden'}>
<small>0{n+1} &nbsp; / &nbsp; {labels[n]}</small><h2 tabindex="-1">{heading}</h2>
<blockquote>{quote}</blockquote><p>{task}</p>
{('<div class="steps">'+choices+'</div>'+facts) if n==2 else ''}
<div class="write">{t('Odpověď rodině a další krok', 'Reply to the family and next action')}</div>
</section>"""
    title = t('Kdo teď zavolá matce?', 'Who calls the mother now?')
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}{CSS}</style>
<main><nav><a href="{ref}">← {t('Druhá návštěva','The second visit')}</a>
<a id="locale" lang="{t('en','cs')}" href="{pages[1-i]}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Vymyšlený případ pro tři kolegy. Odpovědi pište na papír. Vedoucí zkusí první úkol také. Každý list ukažte až po předchozím rozhodnutí.',
      'A fictional case for three colleagues. Work on paper. The supervisor tries the first task too. Reveal each sheet only after the previous decision.')}</p>
<noscript><a href="{ref}p">{t('Přečtěte si celý úkol v příručce.','Read the full exercise in the handbook.')}</a></noscript>
<div class="steps">{controls}</div>{cards}
<section id="review" hidden><small>04 &nbsp; / &nbsp; {labels[-1]}</small>
<h2 tabindex="-1">{t('Co vedoucí přehlédl?','What did the supervisor miss?')}</h2>
<p>{t('Vedoucí opraví svou odpověď jako první. U zápisu záleží na dni podání. Prověřte možnosti podle § 43, občanství matky při narození a co bude potřeba později pro pas. Objednání termínu nemusí stačit.',
      'The supervisor corrects their own answer first. The filing date matters for birth registration. Check the routes under §43, the mother’s citizenship at birth and what the first passport will require. Booking may be insufficient.')}</p>
<p>{t('Zajistěte okamžité posouzení pomoci v nouzi. Výjimku pro nově narozeného občana nelze bez ověření vztáhnout na každé dítě do jednoho roku. Zvlášť řešte obě cesty. Než rodina vyjede, ověřte oprávnění, bezpečí a skutečnou možnost převzetí.',
      'Arrange immediate assessment of distress. Check before extending a newborn exception to every child under one. Address both journeys separately. Verify authority, safety and actual availability for collection before anyone sets out.')}</p>
{keynotes}
<p class="result">{t('Kdo převzal úkol, kdy ověří splnění a kdy rodině dá vědět? Zopakujte jiný případ za měsíc bez vedoucího.',
                      'Who took responsibility, when will they verify completion and when will they tell the family? Repeat with another case in a month without the supervisor.')}</p>
<a href="{ref}a">{t('Stížnost','Complaint')}</a> · <a href="{ref}b">{t('Průkaz','Travel document')}</a> · <a href="{ref}d">{t('Zápis','Registration')}</a> · <a href="{ref}e">{t('První pas','First passport')}</a></section>
<div class="steps"><button id="restart">{t('Od začátku','Start over')}</button><button id="print">{t('Tisk tohoto listu','Print this sheet')}</button></div>
<footer>{t('Výukový příklad. Nepoužívejte osobní údaje. Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.',
           'Training example. Use no personal data. Written by OpenAI Codex (AI). Independent expert review is outstanding.')}</footer>
</main><script>{SCRIPT}</script></html>"""


CSS = """
blockquote{margin:1rem 0;padding:.85rem 1rem;border-left:4px solid #00695d;background:#f4f3ec;font:1.28rem/1.48 Georgia,serif}
.record{background:#ffefd9;border-color:#a54c19}
[aria-pressed=true]{color:white;background:#00695d;border-color:#00695d}
[hidden]{display:none!important}
.write{font-size:.92em;margin-top:1.6em;color:#526675;font-weight:650}
.write:after{display:block;content:'';height:5.5em;background:repeating-linear-gradient(white 0,white calc(1.8em - 1px),#b9cbc8 calc(1.8em - 1px),#b9cbc8 1.8em)}
footer{margin-top:1rem;font-size:.86em;color:#526675}
h2:focus{outline:none}
@page{size:A4;margin:18mm}
@media print{
nav,button,div.steps{display:none!important}
section{padding:1em 0;break-inside:avoid}
h1{font-size:23pt}h2{font-size:18pt}
body{font-size:12pt;line-height:1.37}
.write:after{height:9.1em}
blockquote{font-size:14pt}
}
"""


SCRIPT = """
const all=s=>Array.from(document.querySelectorAll(s));
const cards=all('section'), stages=all('[data-page]'), records=all('[data-record]'), notes=all('.record');
function choose(n){
  records.forEach((b,k)=>b.setAttribute('aria-pressed',String(n===k)));
  notes.forEach((b,k)=>b.hidden=n!==k);
}
function show(n){
  cards.forEach((c,j)=>c.hidden=j!==n);
  stages.forEach((b,j)=>b.setAttribute('aria-pressed',String(n===j)));
  document.getElementById('locale').href=document.getElementById('locale').getAttribute('href').split('#')[0]+'#'+cards[n].id;
  choose(-1);
}
function change(n){
  show(n);
  cards[n].querySelector('h2').focus({preventScroll:true});
  cards[n].scrollIntoView({block:'nearest'});
  if(location.protocol!=='about:')history.replaceState(null,'','#'+cards[n].id);
}
function loadCard(){
  show(Math.max(0,cards.findIndex(c=>c.id===location.hash.slice(1))));
}
records.forEach((b,k)=>b.onclick=()=>choose(k));
stages.forEach((b,k)=>b.onclick=()=>change(k));
document.getElementById('restart').onclick=()=>change(0);
document.getElementById('print').onclick=()=>window.print();
window.addEventListener('hashchange',loadCard);
loadCard();
"""


def check(browser, out):
    from io import BytesIO
    from pypdf import PdfReader
    for i, sheet in enumerate(pages):
        p = browser.new_page()
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.set_content((out/sheet).read_text())
        for width in (320,390,890):
            p.set_viewport_size(dict(width=width,height=820))
            for n,stage in enumerate(('call','urgent','reply','review')):
                p.click(f'[data-page="{n}"]')
                assert p.locator('section:visible').count()==1
                assert p.locator('#'+stage).is_visible()
                assert p.locator('#locale').get_attribute('href')==pages[1-i]+'#'+stage
                assert p.locator('.record:visible').count()==0
                for selected in ([-1,0,1,2] if n==2 else [-1]):
                    if selected>=0:
                        p.click(f'[data-record="{selected}"]')
                        assert p.locator('.record:visible').count()==1
                        assert p.locator('.record').nth(selected).is_visible()
                    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(sheet,width,stage)
                    if width==320:
                        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
                        assert len(pdf.pages)==1,(sheet,stage,selected)
                        text=''.join(pdf.pages[0].extract_text().split())
                        for j,h in enumerate(p.locator('section h2').all_text_contents()):
                            assert (''.join(h.split()) in text)==(j==n),(sheet,n,j)
                        for j,note in enumerate(p.locator('.record').all_text_contents()):
                            assert (''.join(note.split()) in text)==(j==selected),(sheet,n,selected,j)
            p.click('#restart')
            assert p.locator('#call').is_visible() and not errors,errors
        p.close()
    print('Duty exercise checked in both languages with separate calls, all three records and print.')
