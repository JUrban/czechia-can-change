"""A Czech case to run at a staff meeting. The Markdown sheet is the only copy."""
from pathlib import Path
import re

def render(markdown):
    raw=Path('research/leadership/priprava.md').read_text().replace('https://josefurban.eu/czechia-can-change/#','index.html#')
    case,answer=raw.split('\n## Pouze pro závěrečný rozbor\n')
    opening,*rounds=re.split(r'(?m)^\*\*(.+?), (\d+) minut\.[*][*] ',case)
    # The last round also uses the plural genitive.
    assert len(rounds)==18
    total=0
    cards=''
    for i in range(6):
        name,time,text=rounds[3*i:3*i+3]
        total+=int(time)
        cards+=f"""<details {'open' if i==0 else ''}><summary>{i+1}. {name}<span>{time} min</span></summary>
        <section>{markdown(text)}</section></details>"""
    assert total==45
    return f"""<!doctype html>
<html lang="cs"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Porada nad spisem · Co může Česko změnit</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;color:#132d41;font:17px/1.58 "Open Sans",Arial,sans-serif;background:#f6f7f4}}
nav{{background:#132d41}} nav div,main{{max-width:49rem;margin:auto;padding:1rem clamp(1rem,4vw,2.4rem)}}
nav div{{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}}
a{{color:#00615b;text-underline-offset:.2em}}nav a{{color:white}}
h1{{font:normal clamp(2.2rem,4.6vw,3.8rem)/1.07 Georgia,serif;margin:.3em 0}}
.over{{letter-spacing:.11em;font-size:.81rem;font-weight:bold;text-transform:uppercase;color:#00615b}}
button,summary{{font:inherit;font-weight:bold;cursor:pointer}}button{{background:#e2f5eb;color:#132d41;padding:.4em .8em;border:none;border-radius:4px}}
details{{border:1px solid #becfce;margin:.66rem 0;background:white;break-inside:avoid}}summary,section{{padding:1rem}}section{{padding-top:.1rem}}
summary span{{display:inline-block;font-size:.8rem;margin-left:.75em;color:#00615b;white-space:nowrap}}
summary:hover,details[open] summary{{background:#dceee7}}details:last-of-type summary{{color:#91391f}}
:focus-visible{{outline:3px solid #f07930;outline-offset:3px}}
footer{{border-top:1px solid #bcc;margin:2.5rem 0;padding-top:1rem;font-size:.88rem}}
@media print{{nav,.over{{display:none}}body{{background:white;font-size:11pt}}main{{padding:0}}h1{{font-size:22pt}}
summary,section{{padding:0 .6rem}}section p{{margin:.42em 0}}details{{break-inside:avoid}}}}
</style></head>
<body><nav><div><a href="index.html#s00c04a1">← Jak vychovat ředitele</a><button type="button" onclick="window.print()">Vytisknout celý list</button></div></nav>
<main><p class="over">Cvičení pro tři osoby · 45 minut</p>{markdown(opening)}
<p class="over">Zadání otevírejte postupně</p>{cards}
<details><summary>Pouze pro závěrečný rozbor</summary><section>{markdown(answer)}</section></details>
<footer>Pracovní vydání · 30. 12. 2026 · OpenAI Codex (AI) · Nezávislé odborné posouzení chybí.
<p><a href="index.html#s00c04a1m">Půlroční program</a> · <a href="index.html#guide">Obsah a autorství</a></p></footer></main>
<script>
let previouslyClosed=[];
addEventListener('beforeprint',()=>{{
 previouslyClosed=[...document.querySelectorAll('details:not([open])')];
 for(const item of previouslyClosed)item.open=true;
}});
addEventListener('afterprint',()=>{{for(const item of previouslyClosed)item.open=false}});
</script></body></html>"""

def verify(browser,doc):
    p=browser.new_page()
    p.set_content(doc)
    assert p.locator('details[open]').count()==1
    assert p.locator('details').count()==7
    p.evaluate("dispatchEvent(new Event('beforeprint'))")
    assert p.locator('details[open]').count()==7
    p.evaluate("dispatchEvent(new Event('afterprint'))")
    assert p.locator('details[open]').count()==1
    for i in range(1,7):p.locator('summary').nth(i).click()
    assert p.locator('details[open]').count()==7
    for width in [320,380,1000]:
        p.set_viewport_size(dict(width=width,height=820))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
    p.close()
    print('All six rounds, facilitator answer, print state and widths checked.')
