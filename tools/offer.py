"""Bilingual, local working sheet. Do not retain, log or send entries."""
from html import escape
from pathlib import Path
from io import BytesIO

labels=[
 ('Doktorát · Před přijetím nabídky','Doctoral study · Before accepting an offer'),
 ('Sepište podmínky dvakrát','Write the terms down twice'),
 ('Uchazeč a pracoviště vyplní každý svůj list před schůzkou. Porovnejte odpovědi. U rozdílů uveďte, kdo a do kdy je vyjasní. Prázdné místo není příslib.','Candidate and department each complete a copy before meeting. Compare answers. For any difference, record who will settle it and when. A blank is no commitment.'),
 ('Používejte funkce místo jmen. Bez osobních údajů. Stránka nic neodesílá ani neukládá. Obnovením můžete přijít o zápis. Pro vlastní kopii zvolte tisk.','Use roles and omit personal details. This page sends and stores no entries. Reloading can lose your work. Print to keep your own copy.'),
 ('Zpět k textu','Back to the paper'),
 ('Tisk nebo PDF','Print or save PDF'),
 ('Otázka k dořešení','Unresolved'),
 ('Písemně potvrzeno','Confirmed in writing'),
 ('Závisí na podmínce','Conditional'),
 ('Uveďte částku či termín, odpovědnou funkci a podklad.','Enter the amount or date, responsible role and supporting record.'),
 ('Stav odpovědi','Status'),
 ('List slouží k přípravě rozhovoru. Platí smlouvy, rozhodnutí a předpisy. Lhůty běží i během jednání.','Use this for discussion. Contracts, formal decisions and rules govern. Deadlines continue to run.'),
 ('Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','Written by OpenAI Codex (AI). Independent expert review is outstanding.'),
 ('Při změně jazyka se otevře nový prázdný list.','The other language opens a separate blank sheet.'),
]
prompts=[
 ('Rozhodnutí','Decision','Kdy vyprší jiná nabídka? Kdy dostanete smlouvu a první platbu?','When does another offer expire? When will you get the contract and the first payment?'),
 ('Peníze','Money','Oddělte základní stipendium, hrubou mzdu a podmíněnou část. Jak dlouho jsou kryté?','Separate the base scholarship, gross wage and conditional amounts. How long is each covered?'),
 ('Konec grantu','End of grant','Kdo smí převzít výdaj včetně odvodů? Z čeho, od kdy a na jak dlouho?','Who can authorise the cost including employer charges? From which fund, when and for how long?'),
 ('Čas','Time','Kolik hodin vedení měsíčně? Kdo přečte první kapitolu, do kdy a místo čeho?','How many supervision hours per month? Who reads the first chapter, when and in place of what?'),
 ('Práce a výuka','Work and teaching','Co je placená práce? Co patří do studia? Kdo nahradí zrušenou výuku?','Which duties are paid work? Which count towards the degree? Who replaces a cancelled class?'),
 ('Změna vedení','Change of supervisor','Kdo převezme vedení, zajistí přístup k vybavení a nezávislé posouzení autorství?','Who takes over supervision? Who arranges equipment access and an independent authorship review?'),
 ('Oprava','Correction','Kam se obrátit mimo tým? Kdo rozhoduje, co se dá napadnout a do kdy?','Who outside the group can help? Who decides, what can be challenged and by when?'),
 ('Rozdíl mezi listy','Where the sheets differ','Co zůstalo otevřené? Kdo pošle opravu oběma stranám a kdy ji ověříte?','What is still open? Who sends a correction to both parties and when will you check it?'),
]
pages=('nabidka.html','offer.html')
def render(i):
    t=[pair[i] for pair in labels]
    lang=('cs','en')[i]
    other=('English','Česky')[i]
    code=('c','e')[i]
    fields=''
    opts=''.join(f'<option>{s}</option>' for s in t[6:9])
    for n,item in enumerate(prompts,1):
        a,b=item[i],item[2+i]
        fields+=f"""<article>
<div class="line"><h2>{n}. {a}</h2><select aria-label="{a} · {t[10]}">{opts}</select><strong class="status"></strong></div>
<label for="item{n}">{b}</label>
<textarea spellcheck="false" id="item{n}" rows="2" placeholder="{escape(t[9])}"></textarea><div class="paper"></div>
</article>"""
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t[0]} · Co může Česko změnit</title><style>
*{{box-sizing:border-box}}body{{margin:0;color:#132d41;background:#f4f6f4;font:1rem/1.48 'Open Sans',Arial,sans-serif}}
nav{{background:#132d41}} nav div,main{{max-width:48rem;padding:1rem clamp(1rem,4vw,2.4rem);margin:auto}}
nav div,.line{{display:flex;align-items:center;justify-content:space-between;gap:.45rem;flex-wrap:wrap}}
nav a{{color:white;text-underline-offset:.2rem}}button,select,textarea{{font:inherit;color:inherit}}
button{{padding:.5rem .85rem;background:#abebd7;border:0;font-weight:600;cursor:pointer}}a:focus-visible,button:focus-visible,textarea:focus,select:focus{{outline:3px solid #d87c15}}
h1{{font:normal clamp(2.2rem,4.8vw,3.8rem)/1.07 Georgia,serif;margin:.15em 0}}h2,.kicker{{color:#00615b;font-weight:700;font-size:1.04em;margin:0}}
.kicker{{letter-spacing:.07em;text-transform:uppercase;font-size:.81em}}p{{margin:.75rem 0}}
article{{margin:.8rem 0;background:white;padding:1rem;border:1px solid #bfcecb;break-inside:avoid}}
select{{background:#e8f5f0;padding:.3em;border:1px solid #457777}}label{{display:block;margin:.5rem 0}}
textarea{{padding:.55rem;width:100%;resize:vertical;display:block;border:1px solid #749896}}
aside,footer{{font-size:.9em;color:#435969}}footer{{border-top:1px solid #b6c8c8;padding:1em 0}}
.status,.paper{{display:none}}
@page{{size:A4;margin:12mm}}
@media print{{
nav,aside,select,textarea{{display:none}}body{{font-size:10.5pt;background:white;line-height:1.29}}main{{padding:0;max-width:none}}
h1{{font-size:20pt}}p{{margin:.4em 0}}label{{margin:.15em 0}}.status{{display:block;font-size:.92em}}.line{{gap:0}}
article{{padding:.35em 0 .45em;margin:0;border:0;border-top:1px solid #6c8b87}}
.paper{{display:block;min-height:3.35em;white-space:pre-wrap;overflow-wrap:anywhere;border-bottom:1px dotted #8ea6a6}}
footer{{padding:.45em 0}}}}
</style></head>
<body><nav><div><a href="index.html#s00{code}10l1o">← {t[4]}</a><a href="{pages[1-i]}" target="_blank" rel="noopener">{other} →</a><button type="button" onclick="window.print()">{t[5]}</button></div></nav>
<main><p class="kicker">{t[0]}</p><h1>{t[1]}</h1><p>{t[2]}</p><aside>{t[3]} {t[13]}</aside>
<form autocomplete="off" onsubmit="return false">{fields}</form>
<footer>{t[11]}<br>{t[12]}</footer></main>
<script>
for(const item of document.querySelectorAll('article')){{
 const status=item.querySelector('select'),note=item.querySelector('textarea');
 function reflect(){{item.querySelector('.status').textContent=status.value;item.querySelector('.paper').textContent=note.value;}}
 reflect();status.addEventListener('change',reflect);note.addEventListener('input',reflect);window.addEventListener('beforeprint',reflect);
}}
</script></body></html>"""

def check(browser,out):
    from pypdf import PdfReader
    for i,name in enumerate(pages):
        p=browser.new_page()
        p.route('**/*',lambda route:route.abort())
        p.set_content((out/name).read_text())
        assert p.locator('textarea').count()==len(prompts)
        for width in [320,380,940]:
            p.set_viewport_size(dict(width=width,height=820))
            assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.emulate_media(media='print')
        assert len(PdfReader(BytesIO(p.pdf(prefer_css_page_size=True))).pages)==1
        p.emulate_media(media='screen')
        p.locator('select').first.select_option(index=2)
        p.locator('#item1').fill('Review on Monday <draft>')
        p.emulate_media(media='print')
        assert p.locator('.status').first.inner_text()==labels[8][i]
        doc=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True)))
        assert len(doc.pages)==1 and 'Review on Monday <draft>' in doc.pages[0].extract_text()
        p.close()
    print('Both offer sheets, three widths, status changes, blank and filled print checks passed.')
