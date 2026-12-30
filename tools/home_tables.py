"""Build the housing and heat tables from the committed, reviewed extracts."""
def tables(rows, f, table):
    data={}
    eu={(r['source'],r['country'],r['income'],r['age'],r['tenure']):f(r['value'],1)+'%'
        for r in rows('housing-eu') if r['unit']=='PC' and r['household']=='TOTAL' and r['year']=='2025'}
    def pair(src,inc='TOTAL',age='TOTAL',ten='TOTAL'):
        return [eu[src,c,inc,age,ten] for c in ('CZ','NL')]
    data['housing']=table(['People in 2025','CZ burden','NL burden','CZ crowded','NL crowded'],[
        [label]+pair('EUHTR',i,a)+pair('EUHCR',i,a) for label,i,a in (
          ('Everyone','TOTAL','TOTAL'),('All under 18','TOTAL','Y_LT18'),
          ('Lower income','B_60','TOTAL'),('Lower income, under 18','B_60','Y_LT18'),
          ('Lower income, 65+','B_60','Y_GE65'))])
    data['tenure']=table(['Tenure','CZ share','NL share','CZ burden','NL burden'],[
        [label]+pair('EUHTEN',ten=t)+pair('EUHT',ten=t) for label,t in (
          ('Owner, loan','OWN_L'),('Owner, no loan','OWN_NL'),
          ('Market rent','RENT_MKT'),('Reduced or free','RENT_FR'))])
    data['loans']=table(['Quarter','CZK billion','Loans, 000s','Mean, CZK m','Debt service¹'],[
        [r['quarter']]+[f(r[k]) for k in ('volume_czk_bn','count_thousands','size_czk_m')]+[f(r['dsti_pct'])+'%']
        for r in rows('mortgages') if r['quarter'] in ('2025 Q3','2026 Q3')])
    ytd={(r['region'],r['year']):r for r in rows('construction-ytd') if r['through_month']=='10'}
    data['supply']=table(['Jan–Oct','Authorised 25','Authorised 26','Finished 25','Finished 26'],[
        [region]+[f(ytd[region,year][k],0) for k in ('started','completed_office') for year in ('2025','2026')]
        for region in ('Praha','Středočeský','Jihomoravský','Karlovarský','Ústecký','Moravskoslezský','Česko')])
    data['project']=table(['Assumption','Loan / month','Net / year','Break-even / m²','Bill / income'],[
        [r['case'],f(r['monthly_payment'],0),f(r['annual_net'],0).replace('-','−'),f(r['break_even_m2']),f(r['pct_income'],1)+'%']
        for r in rows('project-cash') if r['case'] in ('Reference','Low rate','Both shocks','Lower rent','Energy case')])
    data['warmth']=table(['People in 2025','CZ cold','NL cold','CZ arrears','NL arrears'],[
        [label]+pair('EUHH',i)+pair('EUHA',i) for label,i in (('Everyone','TOTAL'),('Lower income','B_60'))])
    pilot=rows('municipal-pilot')
    hours=[float(r['units'])*float(r['staff_hours_per_unit']) for r in pilot]
    data['townpilot']=table(['Work','Cases','Hours','CZK / hour','Total CZK'],
        [[r['item'],r['units'],f(h,0),f(r['czk_per_hour'],0),f(r['amount'],0)] for h,r in zip(hours,pilot)]+
        [['All lines','',f(sum(hours),0),'',f(sum(int(r['amount']) for r in pilot),0)]])
    return data
