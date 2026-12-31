"""A local rehearsal of four simultaneous absences, with no identifiable inputs."""
from division import STYLE

pages=('nastupci.html','successors.html')

def render(i):
    def t(c,e): return (c,e)[i]
    ref='index.html#s00'+'ce'[i]+'04c1'
    title=t('Kdo zítra podepíše?', 'Who can sign tomorrow?')
    sect=t('Sekce','Section')
    person=t('Osoba','Person')
    matrix=''
    for j,key in enumerate('ABCD'):
        cells=''
        for k in range(1,5):
            name=f'{sect} {key} · {person} {k}'
            cells+=f'<td><label><input type="checkbox" aria-label="{name}" id="v{j}{k}" {"checked" if k<4 else ""}><span aria-hidden="true">✓</span></label></td>'
        matrix+=f'<tr><th scope="row">{key}</th>{cells}<td class="match" id="a{j}"></td></tr>'
    return f"""<!doctype html><html lang="{t('cs','en')}"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLE}
td label{{display:grid;place-items:center;min-height:44px;cursor:pointer;background:#eef4f3}}
td input{{width:22px}}td span{{display:none}}th+th,td{{text-align:center}}
.match{{font-weight:bold}}table{{table-layout:fixed}}th:first-child,th:last-child{{width:18%}}
th{{overflow-wrap:anywhere}}td{{padding:.1em}}h1{{overflow-wrap:anywhere}}
@media print{{td label{{min-height:15pt}}td input:checked+span{{display:inline}}}}
</style><main><nav><a href="{ref}">← {t('Kdo převezme sekci?','Who takes over?')}</a>
<a href="{pages[1-i]}" lang="{t('en','cs')}">{t('English','Česky')}</a></nav>
<h1>{title}</h1>
<p>{t('Všechny čtyři sekce potřebují vedení ve stejný den. Čísla 1 až 4 jsou smyšlené osoby. Zaškrtněte jen člověka se zkušeností, oprávněním a časem. Každý může převzít jedinou sekci.','All four sections need cover on the same day. Numbers 1 to 4 are fictional people. Tick a person only with the experience, authority and time to act. Each can take one section.')}</p>
<noscript>{t('Výpočet potřebuje JavaScript. Příklad je i v textu.','Enable JavaScript for the calculation. See the paper for a worked example.')}</noscript>
<section><small>01 &nbsp; / &nbsp; {t('Současné zastoupení','Simultaneous cover')}</small>
<table><thead><tr><th scope="col">{sect}</th>{''.join(f'<th scope="col">{n}</th>' for n in range(1,5))}<th scope="col">{t('Volba','Choice')}</th></tr></thead><tbody>{matrix}</tbody></table>
<div class="steps">{''.join(f'<button type="button" value="{n}">{s}</button>' for n,s in enumerate([t('Tři na každé místo','Three per role'),t('Čtvrtý pro D','Add 4 for D'),t('Další odchod','Another loss'),t('Slepá ulička','Hidden clash')]))}</div>
<div aria-live="polite" aria-atomic="true"><p class="result" id="answer"></p></div>
<p>{t('Poslední sloupec ukazuje jedno z možných rozdělení s nejvyšším počtem obsazených míst. Pomlčka označuje mezeru. Zkuste ponechat čtyři lidi, ale pro dvě sekce připustit jen stejného jednoho člověka. Která lhůta má přednost?', 'The last column shows one way to fill as many posts as possible. A dash means no cover. Keep four people available but let two sections rely on the same single person. Which deadline has priority?')}</p>
<a href="{ref}e">{t('Jak získat příležitost','How to get an opportunity')}</a></section>
<section><small>02 &nbsp; / &nbsp; {t('Cena uvolnění','Cost of release')}</small>
<h2>{t('Kdo vyřídí původní práci?','Who finishes the old work?')}</h2>
<p>{t('Další skupina potřebuje čtyři školitele. Počítáme s 15 úřady, 150 posouzeními a základní režií každý rok. Částky vyjadřují hodnotu pracovní doby při 750 Kč za hodinu.', 'Each group needs four mentors. Assume 15 offices, 150 assessments and the same coordination effort each year. Amounts value staff time at CZK 750 an hour.')}</p>
<label for="groups">{t('Skupiny po osmi','Groups of eight')} <output id="g" for="groups"></output></label>
<input id="groups" type="range" min="0" max="9" value="1">
<dl aria-live="polite"><dt>{t('Účastníci','Participants')}</dt><dd id="people"></dd>
<dt>{t('Hodiny k zastoupení','Participant hours to cover')}</dt><dd id="cover"></dd>
<dt>{t('Hodiny všech týmů','All staff hours')}</dt><dd id="total"></dd>
<dt>{t('Hodnota v Kč','Value in CZK')}</dt><dd id="cost"></dd></dl>
<p>{t('Než přidáte skupinu, uveďte činnost, kterou zrušíte, nebo zdroj na náhradu. Hodnotu stejné hodiny nezapočítejte dvakrát.','Before adding a group name a task to drop or funding for cover. Avoid counting the same hour twice.')}</p>
<a href="{ref}g">{t('Rozpis','Cost assumptions')}</a> · <a href="research/succession/questions.md">{t('Otázky k rozhovorům','Interview questions')}</a> · <a href="{pages[i][:-4]}pdf">PDF</a></section>
<footer>{t('Cvičení probíhá v prohlížeči. Nezakládá pravomoc rozhodovat.','Local exercise. A match confers no authority to act.')}</footer></main>
<script>{SCRIPT}</script></html>"""

SCRIPT="""
const byId=id=>document.getElementById(id);
const cs=document.documentElement.lang==='cs';
const cell=(i,k)=>byId('v'+i+k);
function assign(rows) {
  const role=[-1,-1,-1,-1,-1];
  function tryRole(r,seen){
    for(let k=1;k<=4;k++){
      if(!(rows[r] & (1<<(k-1))) || seen[k]) continue;
      seen[k]=true;
      if(role[k]<0 || tryRole(role[k],seen)){role[k]=r;return true;}
    }
    return false;
  }
  for(let r=0;r<4;r++)tryRole(r,[]);
  return [0,1,2,3].map(r=>role.indexOf(r));
}
function update(){
  const rows=[0,1,2,3].map(i=>[1,2,3,4].reduce((n,k)=>n+(cell(i,k).checked?1<<(k-1):0),0));
  const result=assign(rows);
  result.forEach((v,i)=>byId('a'+i).textContent=v>0?v:'–');
  const filled=result.filter(v=>v>0).length;
  byId('answer').textContent=(cs?'Obsazeno ':'Covered ')+filled+' / 4 · '+(cs?'bez zastoupení ':'uncovered ')+(4-filled);
  const n=byId('groups').valueAsNumber,t=1040+n*560;
  for(const [id,value] of Object.entries({g:n,people:n*8,cover:n*384,total:t,cost:t*750})){
    byId(id).textContent=value.toLocaleString(cs?'cs-CZ':'en-GB');
  }
}
function preset(n){
  const rows=[[7,7,7,7],[7,7,7,15],[3,3,3,11],[1,1,14,14]][n];
  rows.forEach((mask,i)=>{for(let k=1;k<=4;k++)cell(i,k).checked=!!(mask&(1<<(k-1)));});
  update();
}
document.querySelectorAll('button').forEach(el=>el.onclick=()=>preset(+el.value));
document.querySelectorAll('input').forEach(el=>el.oninput=update);
update();
"""
def check(browser,out):
    from io import BytesIO
    from pypdf import PdfReader
    for i,name in enumerate(pages):
        p=browser.new_page()
        p.set_content((out/name).read_text())
        for w in (320,375,720,1150):
            p.set_viewport_size(dict(width=w,height=820))
            assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'),(name,w)
        for k,n in enumerate([3,4,3,3]):
            p.locator(f'button[value="{k}"]').click()
            assert str(n)+' / 4' in p.locator('#answer').text_content()
        p.locator('button[value="0"]').click()
        p.locator('#v34').click()
        assert '4 / 4' in p.locator('#answer').text_content()
        for n in range(10):
            data=p.evaluate(r"""n=>{byId('groups').value=n;update();return ['people','cover','total','cost'].map(id=>Number(byId(id).textContent.replace(/\D/g,'')))}""",n)
            assert data==[8*n,384*n,1040+560*n,780000+420000*n]
        pdf=PdfReader(BytesIO(p.pdf(prefer_css_page_size=True,print_background=True)))
        assert len(pdf.pages)==1 and '4 / 4' in pdf.pages[0].extract_text(),name
        if not i:
            # Compare augmenting paths with the maximum deficiency over all subsets of roles.
            result=p.evaluate("""()=>Array.from({length:65536},(_,mask)=>{
              const rows=[0,1,2,3].map(i=>(mask>>(4*i))&15);
              const a=assign(rows);
              const hits=a.filter(n=>n>0);
              if(new Set(hits).size!==hits.length || a.some((k,r)=>k>0 && !(rows[r]&(1<<(k-1)))))return -1;
              return hits.length;
            })""")
            for mask,n in enumerate(result):
                rows=[mask>>(4*i)&15 for i in range(4)]
                union=[0]*16
                for s in range(1,16):
                    union[s]=union[s&(s-1)]|rows[(s&-s).bit_length()-1]
                assert n==4-max(s.bit_count()-v.bit_count() for s,v in enumerate(union)),(mask,n)
        p.close()
    print('All 65,536 four-role coverage combinations, ten staffing choices and both print sheets passed.')
