"""Fictional duty handover. No personal data, marks, clocks or remote calls."""
from lxml import html
from division import STYLE
from handouts import CSS, SCRIPT, check_cards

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


def check(browser, out):
    check_cards(browser, out, pages, ('call','urgent','reply','review'))
