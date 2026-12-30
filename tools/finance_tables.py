"""Tabulate the checked extracts for the static reader and PDF."""
from decimal import Decimal as D

def tables(rows, f, table):
    result={}
    changes=[]
    spending=[r for r in rows('budget-amendments') if r['account']=='expenditure']
    for i in range(1,11):
        item=[r for r in spending if r['approved_item']==str(i)]
        plus,=[r for r in item if int(r['change_czk'])>0]
        chapters=', '.join(r['chapter'] for r in item if int(r['change_czk'])<0)
        changes.append([str(i),plus['purpose'],chapters,plus['chapter'],
                        f(D(plus['change_czk'])/1000000,3).removesuffix('.000')])
    result['changes']=table(['Item','Purpose','From','To','CZK million'],changes,'changes')
    cash={(r['item'],r['stage']):r['czk_bn'] for r in rows('state-cash') if r['year']=='2025'}
    result['cash']=table(['2025 state budget','Approved','Revised','Actual'],[
        [label]+[f(cash[code,stage]) for stage in ['approved','revised','actual']]
        for code,label in [('receipts','Receipts'),('outlays','Outlays'),('balance','Balance'),
        ('balance_eu_fm','EU and financial mechanisms'),('balance_ex_eu_fm','Other balance')]])
    functions={(r['code'],r['country']):r for r in rows('spending-functions') if r['year']=='2024'}
    result['functions']=table(['2024 expenditure','CZ','NL','CZ less NL'],[
        [functions[code,'CZ']['measure']]+[functions[code,c]['pct_gdp'] for c in ('CZ','NL')]+
        ['{:+.1f}'.format(D(functions[code,'CZ']['pct_gdp'])-D(functions[code,'NL']['pct_gdp']))]
        for code in [f'GF{n:02d}' for n in range(1,11)]+['TOTAL']],'functions')
    panel={(r['code'],r['year'],r['country']):r['pct_gdp'] for r in rows('eu-fiscal')}
    result['fiscal']=table(['General government','CZ 2019','NL 2019','CZ 2025','NL 2025'],[
        [label]+[panel[code,y,c] for y in ['2019','2025'] for c in ['CZ','NL']]
        for code,label in [('GD','Gross debt'),('B9','Balance'),('D41PAY','Interest payable'),('P51G','Gross fixed investment')]])
    imf={(r['source'],r['country']):r['pct_gdp'] for r in rows('imf-fiscal') if r['year']=='2025'}
    result['imf']=table(['General government, 2025','Czechia','Netherlands','Singapore'],[
        [name]+[imf[src,c] for c in ('CZE','NLD','SGP')] for name,src in
        [('Gross debt','IMFDEBT'),('Balance','IMFBAL')]])
    result['pensions']=pension_table(rows, f, table)
    result['debtchart']=debt_chart(panel)
    result['staffhours']=workload(rows,f,table)
    return result

def pension_table(rows, f, table):
    source={(int(r['year']),int(r['through_month'])):r for r in rows('pension-cash')}
    cells=[]
    for year,month in [(2023,12),(2024,12),(2025,12),(2025,10),(2026,10)]:
        period=('Full year ' if month==12 else 'Jan–Oct ')+str(year)
        cells.append([period]+[f(source[year,month][k]) for k in ['contributions_bn','outlays_bn','balance_bn']])
    return table(['Period','Contributions','Outlays','Balance'],cells,'pensions')
def debt_chart(panel):
    """Accessible two-series line figure. Inline vectors survive PDF printing."""
    y=lambda v: 34+(70-float(v))*4.12
    x=lambda year: 46+(year-2014)*49
    parts=['''<figure class="debt-chart">
    <figcaption>General government gross debt &nbsp; / &nbsp; percentage of GDP</figcaption>
    <svg viewBox="0 0 624 263" role="img" aria-labelledby="dtitle ddesc">
    <title id="dtitle">Czech and Dutch public debt, 2014 to 2025</title>
    <desc id="ddesc">After a rise in 2020, the Czech ratio continued to rise overall and the Dutch ratio fell. They ended at 44.2 and 44.7 percent respectively.</desc>
    <g font-size="13" fill="#324c5e">''']
    for v in range(20,71,10):
        parts.append(f'<path d="M46 {y(v)} H585" stroke="#bccbcf"/><text x="35" y="{y(v)+4}" text-anchor="end">{v}</text>')
    for year in [2014,2016,2018,2020,2022,2025]:
        parts.append(f'<text x="{x(year)}" y="260" text-anchor="middle">{year}</text>')
    for code,label,color,dash,lx in [('CZ','Czechia','#00675f','none',46),('NL','Netherlands','#a13d26','7 4',180)]:
        pts=[(x(yr),round(y(panel['GD',str(yr),code]),2)) for yr in range(2014,2026)]
        poly=' '.join(f'{a},{b}' for a,b in pts)
        parts.append(f'<path d="M{lx} 12 h32" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>')
        parts.append(f'<text x="{lx+39}" y="16" font-weight="600" fill="{color}">{label}</text>')
        parts.append(f'<polyline points="{poly}" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>')
        for a,b in pts:
            if code=='CZ':parts.append(f'<circle cx="{a}" cy="{b}" r="3.3" fill="{color}"/>')
            else:parts.append(f'<rect x="{a-3}" y="{b-3}" width="6" height="6" fill="{color}"/>')
        dy=18 if code=='CZ' else -6
        parts.append(f'<text x="590" y="{pts[-1][1]+dy}" font-weight="bold" fill="{color}">{panel["GD","2025",code]}</text>')
    return ''.join(parts)+'</g></svg></figure>'

def workload(rows, f, table):
    names=['Adopted amendments','Pension transfers','EU reimbursement groups','Nuclear loan schedule','Fare contracts or routes','Position files']
    dat=[r for r in rows('implementation') if r['action'].startswith('B')]
    assert len(names)==len(dat)
    cells=[]
    for title,r in zip(names,dat):
        n,h=int(r['unit_count']),int(r['hours_each'])
        cells.append([title,str(n),str(h),str(n*h),f(n*h*int(r['assumed_czk_hour']),0)])
    return table(['Review','Units','Hours each','Hours','CZK'],cells)
