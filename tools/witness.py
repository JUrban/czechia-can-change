"""Fictional complaint exercise. One record at a time, printable without the key."""
from lxml import html
from division import STYLE
from handouts import CSS, SCRIPT, check_cards

pages = ('svedek.html', 'witness.html')
steps = ('source', 'silence', 'witness', 'review')


def render(i, parts):
    def t(czech, english):
        return (czech, english)[i]
    lang = t('cs','en')
    key = '00'+t('c','e')+'06p1'
    ref = 'index.html#s'+key
    chapter = next(p[4] for p in parts if p[0]==key+'v')
    prompt = html.fragment_fromstring(chapter, create_parent='div').xpath('string(./blockquote/p)').strip()
    assert prompt
    variants = [
        ('A', t('Slyšela jsem ve 21.10, jak pacient pomoc odmítl. Zprávy o události jsem předtím nečetla.',
                'At 9.10 pm I heard the patient decline help. I had not read the reports.'),
         t('Nové přímé svědectví o odmítnutí. Prověřte čas a možnost slyšet rozhovor. Volání ve 20.40 zůstává samostatnou otázkou.',
           'A new direct account of refusal. Check the time and what she could hear. The 8.40 pm call remains a separate question.')),
        ('B', t('Byla jsem vedle. Vedoucí mi večer řekl, že pacient pomoc odmítl. Rozhovor jsem neslyšela.',
                'I was next door. That evening the supervisor told me the patient had refused help. I did not hear the conversation.'),
         t('Další větev stejného vyprávění. Může pomoci určit, kdy již tvrzení zaznělo. Nevytváří druhé přímé svědectví o odmítnutí.',
           'Another branch of the same account. It can help date the assertion. It supplies no second direct observation of refusal.')),
        ('C', t('Ve 20.40 jsem slyšela, jak žádá o pomoc. Za minutu jsem musela odejít. Nevím, co bylo dál.',
                'At 8.40 pm I heard him ask for help. I had to leave a minute later. I have no idea what happened next.'),
         t('Podporuje tvrzení o žádosti. Neříká, zda pomoc dorazila, ani zda ji pacient později přijal.',
           'Supports the claim that help was sought. It cannot say whether help arrived or whether the patient later accepted it.')),
    ]
    choices = ''.join(f'<button data-record="{n}" type="button">{label}</button>' for n,(label,_,_) in enumerate(variants))
    facts = ''.join(f'<blockquote class="record" hidden><b>{label}</b> · {fact}</blockquote>' for label,fact,_ in variants)
    notes = ''.join(f'<p><b>{label}</b> · {note}</p>' for label,_,note in variants)
    labels = [t('Původ','Source'), t('Lhůta','Deadline'), t('Svědkyně','Witness'), t('Rozbor','Review')]
    controls = ''.join(f'<button data-page="{n}" type="button">{n+1} · {s}</button>' for n,s in enumerate(labels))
    tasks = [
        (t('Odkud se věta vzala?', 'Where did the sentence come from?'), prompt,
         t('Pacient mluví o 20.40, policista o 21.10. Označte původ každého údaje. Co se může stát v jediném večeru? O co opíráte svůj závěr?',
           'The patient means 8.40 pm. The officer means 9.10 pm. Trace each statement to its source. What could happen in a single evening? What supports your conclusion?'),
         t('Co víme a co chybí','What we know and what is missing')),
        (t('První dopis z kraje','The region’s first letter'),
         t('Stížnost nemocnici došla. Lhůta marně uplynula bez prodloužení. Odpověď tedy nepřikládám. Stěžuji si i na postup Policie ČR a toho vedoucího.',
           'The hospital received my complaint. The deadline passed without an extension. I have no reply to attach. I also object to the conduct of the state police and that supervisor.'),
         t('Píše sám pacient. Kraj je příslušný pro část o nemocnici. Napište první tři věty. Jak ověříte doručení? Kdo vyřídí druhou část? Kdo by neměl vést rozhovor?',
           'The patient is the author. The region has jurisdiction over the hospital part. Draft the first three sentences. How do you verify delivery? Who takes the other part? Who should stay out of the conversation?'),
         t('Odpověď pacientovi','Reply to the patient')),
        (t('Přihlásila se svědkyně','A witness comes forward'),
         t('Vedoucí skupiny vybere jednu z výpovědí A, B nebo C. Zatím žádnou jinou neukazujte.',
           'The facilitator chooses one account, A, B or C. Keep the others out of sight.'),
         t('Vraťte se ke svému prvnímu závěru. Co potvrzuje nezávislý zdroj? Jak se změní vaše odpověď pacientovi?',
           'Return to your first conclusion. What has independent support? How does your answer to the patient change?'),
         t('Co měníme a proč','What changes and why')),
    ]
    cards = ''
    for n,(heading,quote,task,blank) in enumerate(tasks):
        reveal = '<div class="steps">'+choices+'</div><div aria-live="polite">'+facts+'</div>' if n==2 else ''
        cards += f"""<section id="{steps[n]}" {'' if n==0 else 'hidden'}>
<small>0{n+1} &nbsp; / &nbsp; {labels[n]}</small><h2 tabindex="-1">{heading}</h2>
<blockquote>{quote}</blockquote>{reveal}<p>{task}</p>
<div class="write">{blank}</div></section>"""
    title = t('Kolik máme svědků?', 'How many witnesses?')
    return f"""<!doctype html><html lang="{lang}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}{CSS}</style>
<main><nav><a href="{ref}">← {t('Kdo to viděl?','Who saw it?')}</a>
<a id="locale" lang="{t('en','cs')}" href="{pages[1-i]}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Vymyšlený případ pro nemocnici, policii a kraj. Každý odpoví na papír sám. Začněte až po zajištění bezpečí a důkazů. Neprobírejte skutečné případy.',
      'An invented case for a hospital, police and a region. Answer individually on paper. Assume immediate safety and evidence preservation are covered. Use no real cases.')}</p>
<noscript><a href="{ref}v">{t('Celé cvičení v příručce','Full exercise in the handbook')}</a></noscript>
<div class="steps">{controls}</div>{cards}
<section id="review" hidden><small>04 &nbsp; / &nbsp; {labels[-1]}</small>
<h2 tabindex="-1">{t('Co změní druhá výpověď?', 'What does a second account change?')}</h2>
<p>{t('U odmítnutí vede první stopa k policistovi. Ověřte, zda to sám slyšel. Žádost a odmítnutí se nevylučují. Tři zápisy ještě neznamenají tři přímé svědky.',
      'Trace the refusal back to the officer. Did the officer personally hear it? A request and a later refusal can coexist. Three records need not mean three direct witnesses.')}</p>
<p>{t('Ověřte přijetí a lhůtu. Při marném uplynutí nežádejte neexistující odpověď. Vysvětlete další postup u obou částí. Chraňte údaje a zajistěte nestranné posouzení mimo dotčeného vedoucího.',
      'Verify receipt and the deadline. After expiry without a response, do not demand a nonexistent reply. Explain both routes. Protect information and ensure assessment independent of the supervisor concerned.')}</p>
{notes}
<p class="result">{t('Za měsíc dejte zástupci jinou výpověď. Kdo zkontroluje příští podání?',
                  'Give the deputy another variant in a month. Who will check the next complaint?')}</p>
<a href="{ref}i">{t('Singapur','Singapore')}</a> · <a href="{ref}l">{t('Nizozemsko','Netherlands')}</a> · <a href="{ref}q">{t('Kraj','Region')}</a> · <a href="{ref}r">{t('Policie','Police')}</a></section>
<div class="steps"><button id="restart">{t('Od začátku','Start over')}</button><button id="print">{t('Tisk tohoto listu','Print this sheet')}</button></div>
<footer>{t('Výukový příklad. Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.',
           'Teaching example. Written by OpenAI Codex (AI). Independent expert review is outstanding.')}</footer>
</main><script>{SCRIPT}</script></html>"""


def check(browser, out):
    check_cards(browser, out, pages, steps)
