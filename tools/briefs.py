"""Typeset selected papers separately. Use absolute evidence destinations outside each brief."""
from pathlib import Path
import shutil
from lxml import html

root='https://josefurban.eu/czechia-can-change/'
papers=[
        ('c','cs','Přijde dopis?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','dopis.pdf',['08s1']+['08s1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('e','en','Will a letter come?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','letter.pdf',['08s1']+['08s1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('c','cs','V pátek po soudu','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','patek.pdf',['04r1']+['04r1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('e','en','Friday after court','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','friday.pdf',['04r1']+['04r1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('c','cs','Pět korun za pytlík','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','pytlik.pdf',['01v1']+['01v1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('e','en','Five crowns a bag','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','orders.pdf',['01v1']+['01v1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('c','cs','Máme soutěžit znovu?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','soutez.pdf',['04p1']+['04p1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('e','en','Should we invite bids again?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','bids.pdf',['04p1']+['04p1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('c','cs','Kdo převezme sekci?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','nastupci.pdf',['04c1']+['04c1'+s for s in 'abcdefghi']),
        ('e','en','Who takes over?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','successors.pdf',['04c1']+['04c1'+s for s in 'abcdefghi']),
        ('c','cs','Kdo učí pátý týden?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','paty-tyden.pdf',['09r1']+['09r1'+s for s in 'abcdefghijklmnopqrs']),
        ('e','en','Who teaches in week five?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','week-five.pdf',['09r1']+['09r1'+s for s in 'abcdefghijklmnopqrs']),
        ('c','cs','Komu patří mez?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','mez.pdf',['07p1']+['07p1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('e','en','Who owns the strip?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','strip.pdf',['07p1']+['07p1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('c','cs','Kdo to viděl?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','svedek.pdf',['06p1']+['06p1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('e','en','Who saw it?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','witness.pdf',['06p1']+['06p1'+s for s in 'abcdefghijklmnopqrstuvw']),
        ('c','cs','Druhá návštěva','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','cesta.pdf',['10t1']+['10t1'+s for s in 'abcdefghijklmnopqrs']),
        ('e','en','The second visit','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','journey.pdf',['10t1']+['10t1'+s for s in 'abcdefghijklmnopqrs']),
        ('c','cs','Kdo doplatí kurz?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','kurz.pdf',['09t1']+['09t1'+s for s in 'abcdefghijklmnopqrs']),
        ('e','en','Who pays the balance?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','course.pdf',['09t1']+['09t1'+s for s in 'abcdefghijklmnopqrs']),
        ('c','cs','Dobré výsledky','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','hodnoceni.pdf',['04b1']+['04b1'+s for s in 'abcdefghijklmnopqrs']),
        ('e','en','A good rating','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','rating.pdf',['04b1']+['04b1'+s for s in 'abcdefghijklmnopqrs']),
        ('c','cs','Máme počkat?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','lhuta.pdf',['04j1']+['04j1'+s for s in 'abcdefghijklmnopq']),
        ('e','en','Should we wait?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','deadline.pdf',['04j1']+['04j1'+s for s in 'abcdefghijklmnopq']),
        ('c','cs','Proč Česko ztrácí a co s tím','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','proc-cesko.pdf',['01']+['010'+s for s in 'abcdefghi']),
        ('c','cs','Kdo se ozve pacientce?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','pacientka.pdf',['06f1']+['06f1'+s for s in 'abcdefghijklmnopq']),
        ('e','en','Who calls the patient?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','patient.pdf',['06f1']+['06f1'+s for s in 'abcdefghijklmnopq']),
        ('c','cs','Po hlasování','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','hlasovani.pdf',['03d1']+['03d1'+s for s in 'abcdefghijklmnopq']),
        ('e','en','After the vote','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','vote.pdf',['03d1']+['03d1'+s for s in 'abcdefghijklmnopq']),
        ('c','cs','Kdo převezme tým','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','tym.pdf',['10l1']+['10l1'+s for s in 'abcdefghijklmnopq']),
        ('e','en','Who takes over the lab?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','lab.pdf',['10l1']+['10l1'+s for s in 'abcdefghijklmnopq']),
        ('c','cs','Když žádost nedojde','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','rizeni.pdf',['08p1']+['08p1'+s for s in 'abcdefghijk']),
        ('e','en','Missing applications','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','permits.pdf',['08p1']+['08p1'+s for s in 'abcdefghijk']),
        ('c','cs','Kdo naučí ředitele rozhodovat?','Co může Česko změnit','Text vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení chybí.','lide.pdf',['04a1']+['04a1'+s for s in 'abcdefghijklmno']),
        ('e','en','Who teaches a director to decide?','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','leaders.pdf',['04a1']+['04a1'+s for s in 'abcdefghijklmno']),
        ('e','en','Why Czechia trails and what to change','What Czechia can change','Written by OpenAI Codex (AI). Independent expert review is outstanding.','why-czechia.pdf',['01']+['010'+s for s in 'abcdefghi'])]

def render(browser,doc,style,out,version):
    book=html.fromstring(doc)
    for code,lang,heading,site,review,name,keys in papers:
        pages=[]
        for i,suf in enumerate(keys,1):
            k='s00'+code+suf
            art=book.get_element_by_id(k)
            contents=html.tostring(art.xpath('./div[@class="copy"]')[0],encoding='unicode')
            contents=contents.replace('href="#','href="'+root+'#')
            exercise=''
            if name in ('dopis.pdf','letter.pdf'):
                action='Vyzkoušet lhůty' if code=='c' else 'Test the dates'
                exercise=f'<a style="text-decoration:underline" href="{root}{name[:-3]}html">{action}</a>'
            if name in ('patek.pdf','friday.pdf'):
                action='Přehrát pátek' if code=='c' else 'Try Friday'
                exercise=f'<a style="text-decoration:underline" href="{root}{name[:-3]}html">{action}</a>'
            if name in ('pytlik.pdf','orders.pdf'):
                action='Co dokládá spis?' if code=='c' else 'Read the file'
                exercise=f'<a style="text-decoration:underline" href="{root}{name[:-3]}html">{action}</a>'
            if name in ('soutez.pdf','bids.pdf'):
                action='Přepočítat nabídky' if code=='c' else 'Compare bids'
                exercise=f'<a style="text-decoration:underline" href="{root}{name[:-3]}html">{action}</a>'
            if name in ('paty-tyden.pdf','week-five.pdf'):
                action='Přepočítat rozvrh' if code=='c' else 'Recalculate cover'
                exercise=f'<a style="text-decoration:underline" href="{root}{name[:-3]}html">{action}</a>'
            pages.append(f"""<article id="{k}" lang="{lang}" class="sheet paper">
<div class="running"><a href="{root}">{site}</a>{exercise}<span>31. 12. 2026 · {version}</span></div>
{contents}
<div class="foot"><a href="{root}#guide">{review}</a><span>{i} / {len(keys)}</span></div></article>""")
        css='.paper .foot a:last-of-type{margin-left:0;color:#526675}.paper .foot{font-size:9pt}'
        text=f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>{heading}</title><style>{style}{css}</style></head><body><main>{"".join(pages)}</main></body></html>'
        p=browser.new_page()
        p.route('https://**/*',lambda route:route.abort())
        p.set_content(text)
        p.emulate_media(media='print')
        p.evaluate('document.fonts.ready')
        gaps=p.evaluate("""() => [...document.querySelectorAll("article")].map(s=>s.querySelector(".foot").getBoundingClientRect().top-s.querySelector(".copy").getBoundingClientRect().bottom)""")
        assert len(gaps)==len(keys) and min(gaps)>12,gaps
        dest=Path('output/pdf')/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        p.pdf(path=dest,prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
        p.close()
        shutil.copy(dest,out/name)
        print(name,'minimum footer clearance',int(min(gaps)))
