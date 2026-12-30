"""Bilingual attendance figure and tests for the standalone Czech worksheet."""
from decimal import Decimal as D

def chart(rows,cs):
    values=[int(r['hours']) for r in rows('care-calendar') if r['weekdays']=='234' and r['hours_per_day']=='10']
    assert len(values)==12 and sum(x>120 for x in values)==8
    title='Hodiny za měsíc v roce 2027, úterý až čtvrtek po 10 h' if cs else 'Monthly hours in 2027, Tuesday to Thursday at 10 hours'
    months=('Led Úno Bře Dub Kvě Čvn Čvc Srp Zář Říj Lis Pro' if cs else 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec').split()
    out=f'<figure class="caretime"><figcaption>{title}</figcaption><div>'
    for month,hours in zip(months,values,strict=True):
        color='var(--coral)' if hours>120 else 'var(--teal)'
        out+=f'<span>{month}<i aria-hidden="true" style="border-top:{(hours-120)*1.6}px solid {color}"></i><b style="color:{color}">{hours}</b></span>'
    note='Výška sloupce ukazuje hodiny nad 120. Před odečtením svátků a absencí.' if cs else 'Bar height gives hours above 120. Before holidays and absences.'
    return out+f'</div><small>{note}</small></figure>'
def verify(p,document,rows):
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(document)
    test=rows('care-calendar')
    got=p.evaluate("""data=>data.map(r=>{
        const {days,hours}=attendance(r.weekdays,+r.month,+r.hours_per_day)
        return [days,hours,Math.max(0,hours-120),Math.max(0,hours-150)]})""",test)
    for r,a in zip(test,got,strict=True):
        assert a==[int(r[k]) for k in ('days','hours','over_120','over_150')]
    def cents(v):
        assert D(v)*100==int(D(v)*100)
        return int(D(v)*100)
    test=rows('care-fees')
    got=p.evaluate("""data=>data.map(r=>{
        const a=invoice(+r.year,+r.days_per_week,+r.days,+r.price_before_cap)
        return [a.base,a.limit,a.bill,a.repayment,a.net]})""",test)
    for r,a in zip(test,got,strict=True):
        assert a==[cents(r[k]) for k in ('town_base','fee_limit','invoice','town_payment','family_balance')],(r,a)
    test=rows('care-shifts')
    got=p.evaluate("""data=>data.map(r=>{
        const a=staffing(+r.loaded_hour,+r.cover_pct,+r.daily_users,290)
        return [a.cost,a.unit,a.outside,a.delta,a.threshold]})""",test)
    for r,a in zip(test,got,strict=True):
        assert a==[cents(r[k]) for k in ('additional_czk','czk_per_day','alternative_czk','difference_czk')]+[(int(r['additional_czk'])+289)//290],(r,a)
    def content(k):
        return ' '.join(p.inner_text('#'+k).split())
    assert '140 h' in content('calendar') and p.locator('#yearly .over').count()==8
    p.fill('#miss','20.25')
    assert '119,75 h' in content('calendar')
    p.click('#yearly button:nth-child(2)')
    assert 'Přesně na hranici' in content('calendar') and p.input_value('#miss')=='0'
    p.fill('#miss','121')
    assert p.is_visible('#calendar .err')
    p.fill('#hours','')
    assert not p.locator('#yearly button').count()
    p.click('#resetA')
    assert '411,60 Kč' in content('fees')
    p.select_option('#year','2027')
    assert '457,20 Kč' in content('fees')
    p.fill('#weekly','4')
    assert 'nakonec zaplatí 0 Kč' in content('fees')
    p.fill('#weekly','1')
    assert p.is_visible('#fees .err')
    p.click('#resetB')
    p.fill('#price','340.25')
    assert '4 083 Kč' in content('fees')
    p.click('#resetB')
    assert 'Levnější o 1 200 Kč' in content('shifts')
    p.fill('#rate','420')
    p.fill('#cover','40')
    p.fill('#users','8')
    assert '163 dní' in content('shifts') and 'Dražší o 640 Kč' in content('shifts')
    p.fill('#alt','0')
    assert p.is_visible('#shifts .err')
    p.click('#resetC')
    assert '116 dní' in content('shifts')
    p.click('summary')
    assert '06:45–16:45' in content('span') and 'celkem 120 min' in content('span')
    p.fill('#trip','0')
    assert 'celkem 60 min' in content('span')
    p.click('#transfer')
    assert p.input_value('#hours')=='9' and '126 h' in content('calendar')
    p.fill('#handover','1')
    assert p.is_disabled('#transfer')
    p.fill('#open','19:00')
    assert p.is_visible('#span .err')
    p.fill('#close','21:00')
    assert 'celkem 512 min' in content('span')
    p.fill('#open','07:45')
    p.fill('#close','15:45')
    p.fill('#handover','15')
    p.fill('#trip','30')
    p.click('#transfer')
    for w in [320,380,768,1180]:
        p.set_viewport_size(dict(width=w,height=970))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth"),w
        p.screenshot(path=f'output/care-{w}.png',full_page=True)
    assert not errors,errors
    print('Care calculator verified for 300 schedules, 288 invoices and 36 staffing choices. Inputs and layouts passed.')
