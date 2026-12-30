"""Build the offline calculator and verify its results against Python fixtures."""
from pathlib import Path

def render(rows,embed):
    caps=rows('pay-rents')
    both={(r['district'],r['group']):int(r['two']) for r in caps}
    data={r['district']:[int(r['one']),both[r['district'],'all_vulnerable'],int(r['two'])]
        for r in caps if r['group']=='standard'}
    assert len(data)==77
    return Path('tools/pay.html').read_text().replace('@@CAPS@@',embed(data))

def verify(p,document,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(document)
    assert p.locator('#district option').count()==77
    fixtures=rows('pay-households')
    actual=p.evaluate("""data=>data.map(r=>{
        const z=calc(r.case,'Praha',+r.gross,+r.rent);
        return [z.net,z.total,z.award,z.housing,z.work,z.potential,Math.round(z.child*10000)]
    })""", fixtures)
    for r,a in zip(fixtures,actual,strict=True):
        expected=[float(r[k]) for k in ('net','resources','benefit','housing','work','potential_work')]
        assert a==expected+[round(float(r['child'])*10000)],(r,a)
    data=rows('pay-districts')
    results=p.evaluate("""data=>data.map(r=>{
        const a=calc(r.case,r.district,+r.gross,10000),b=calc(r.case,r.district,+r.gross+1000,10000)
        return [a.limit,a.award,b.award,b.after-a.after]
    })""",data)
    for line,v in zip(data,results,strict=True):
        assert v==[int(line[k]) for k in ('ceiling','benefit_before','benefit_after','gain')]
    def change(n):
        assert p.is_visible('#out') and p.inner_text('#delta')==n+' Kč'
    change('+220')
    p.click('#cheap')
    change('−209')
    assert p.is_visible('#loss') and '368,50' in p.inner_text('#loss')
    p.fill('#rent','10000')
    change('+88')
    assert not p.is_visible('#loss')
    p.click('#family')
    change('+129')
    p.select_option('#who','parent16')
    change('+139')
    p.fill('#gross','26100')
    assert p.is_visible('#err') and not p.is_visible('#out')
    p.click('#base')
    p.fill('#rent','')
    assert p.is_visible('#err') and not p.is_visible('#out')
    p.click('#base')
    p.select_option('#district','Bruntál')
    change('+220')
    assert '2133' in ''.join(p.inner_text('#results').split())
    p.click('#cheap')
    p.click('summary')
    for w in [320,380,768,1180]:
        p.set_viewport_size(dict(width=w,height=1000))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/pay-{w}.png',full_page=True)
    assert not errors,errors
    print('Pay calculator checked against 909 cases and 308 district pairs. Presets, invalid inputs and layouts passed.')

def plot(rows,cs):
    """Show discrete raise amounts. Connecting them would hide the jump."""
    points={int(r['gross']):int(r['resources']) for r in rows('pay-households')
        if r['case']=='regular' and r['rent']=='4250'}
    title=('Změna příjmu včetně dávky při nájmu se službami 4 250 Kč' if cs else
        'Change in income with benefits, rent and services set at CZK 4,250')
    g=('Přidáno hrubého' if cs else 'Gross raise')
    n=('Změna celkem' if cs else 'Total change')
    fmt=lambda x:format(x,'+,').replace('-','−').replace(',',' ' if cs else ',')
    content=f'<figure class="gain"><figcaption>{title}</figcaption><div><b>{g}</b><b>{n}</b></div>'
    for step in range(200,1001,200):
        amount=points[22400+step]-points[22400]
        color='#a13d26' if amount<0 else '#02665e'
        start=50+min(0,amount)/8
        bar=f'<svg aria-hidden="true" width="100%" height="16"><rect width="100%" height="1" y="7.5" fill="#d2dfdf"/><rect x="{start}%" width="{abs(amount)/8}%" y="3" height="10" fill="{color}"/><rect x="50%" width="1" height="16" fill="#132d41"/></svg>'
        content+=f'<div><span>{fmt(step)}</span>{bar}<b style="color:{color}">{fmt(amount)}</b></div>'
    return content+'</figure>'
