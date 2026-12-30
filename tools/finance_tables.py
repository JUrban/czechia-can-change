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
    return result

def pension_table(rows, f, table):
    source={(int(r['year']),int(r['through_month'])):r for r in rows('pension-cash')}
    cells=[]
    for year,month in [(2023,12),(2024,12),(2025,12),(2025,10),(2026,10)]:
        period=('Full year ' if month==12 else 'Jan–Oct ')+str(year)
        cells.append([period]+[f(source[year,month][k]) for k in ['contributions_bn','outlays_bn','balance_bn']])
    return table(['Period','Contributions','Outlays','Balance'],cells,'pensions')
