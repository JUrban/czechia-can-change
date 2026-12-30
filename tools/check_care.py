"""Independent checks for the childcare policy review."""
import csv,json,re,subprocess
from datetime import date,timedelta
from fractions import Fraction as F
from pathlib import Path
from lxml import html

def validate(read,raw=False):
    a=read('care-admissions')
    assert len(a)==15 and len(set(row['area'] for row in a))==15
    for k in list(a[0])[2:]:assert int(a[0][k])==sum(int(r[k]) for r in a[1:])
    for r in a:
        n,entry,no,waiting,stop,u,*tail=map(int,list(r.values())[2:])
        assert n==entry+no+waiting+stop and u==sum(tail[:4])
        assert max(0,tail[1]+tail[4]-no)<=tail[-2]<=tail[-1]<=min(tail[1],tail[4])
    assert [int(a[0][k]) for k in ('all','refused','catchment_refused','under3_refused','overlap_low','overlap_high')]==[155641,29197,17107,16290,4425,13993]
    founders=read('care-founders')
    for k in list(founders[0])[1:]:
        assert int(a[0][k])==sum(int(v[k]) for v in founders[1:])==int(founders[0][k])
    cal=read('care-calendar')
    assert len(cal)==300
    for r in cal:
        mon=int(r['month'])
        days=sum(d.month==mon and str(d.isoweekday()) in r['weekdays'] for d in
                 (date(2027,mon,1)+timedelta(days=i) for i in range(31)))
        assert days==int(r['days'])
        hours=days*int(r['hours_per_day'])
        assert hours==int(r['hours'])
        for limit in [120,150]:
            assert int(r['over_'+str(limit)])==max(0,hours-limit)
    fees=read('care-fees')
    assert len(fees)==288
    for r in fees:
        year,wage,plan,n,price,base,limit,bill,reimburse,rest=map(F,r.values())
        assert (wage,base)=={2026:(22400,343),2027:(24900,381)}[year]
        assert limit==F(10+(plan<4),10)*base
        assert bill==min(price,limit)*n==reimburse+rest and reimburse==min(price,base)*n
    assert len(read('care-shifts'))==36
    for r in read('care-shifts'):
        base,risk,n,h,cost,day,alt,diff=map(F,r.values())
        assert h==80 and abs(day-4*base*(100+risk)/(100*n))<=F(1,200)
        assert cost==80*base*(100+risk)/100==diff+alt and alt==5800*n
    for r in read('care-allowance'):
        families,months,amount,pct,cash,later,net=map(F,r.values())
        assert cash==families*months*amount==net+later and later*100==cash*pct
    hours=read('care-formal')
    assert len(hours)==72
    for r in hours:
        z,part,long,t=map(F,list(r.values())[3:])
        assert t==part+long and abs(z+t-100)<=F(1,10)
    nl=read('care-dutch')
    assert len(nl)==138
    for year,top in [('2026',56412),('2027',71903)]:
        rates=[r for r in nl if r['year']==year]
        assert len(rates)==69 and rates[-1]['upper_eur']==''
        assert max(int(t['upper_eur']) for t in rates if F(t['first_pct'])==96)==top
        assert all(int(x['upper_eur'])+1==int(y['lower_eur']) for x,y in zip(rates,rates[1:]))
    sg=read('care-singapore')
    assert len(sg)==128
    for r in sg:
        assert int(r['hhi_from_sgd'])<=int(r['hhi_to_sgd'] or '99999')
        if r['service']=='child' and r['programme']=='full':
            if r['hhi_from_sgd']=='0':
                assert max(740-int(r['basic_sgd'])-int(r['additional_max_sgd']),int(r['minimum_payment_sgd']))==3
    if raw:check_raw(a,nl,sg,hours)
    print('Preschool applications, 300 timetables, 288 fee cases, staffing, fiscal scenarios and foreign schedules checked.')

def check_raw(a,nl,sg,hours):
    cache=Path('.cache')
    # Reconstruct the join intervals from the two margins including the published girls subset.
    def lines(k):
        page=html.fromstring((cache/k).read_text(encoding='cp1250'))
        return [[v.text_content().strip() for v in row.xpath('./td')] for row in page.xpath('//table[@class="tbl"]/tr')]
    gr=lines('KIRGIRL')[7::5]
    fin=lines('KIRFIN')[5:20]
    for i,r in enumerate(a[1:],1):
        ng,ug=map(int,gr[i][-10:-8])
        cg=int(fin[i][-5])
        nb=int(r['refused'])-ng
        ub=int(r['under3_refused'])-ug
        cb=int(r['catchment_refused'])-cg
        # Maximise or minimise how many young refusals can sit outside the catchment.
        assert ug+ub-min(ng-cg,ug)-min(nb-cb,ub)==int(r['overlap_low'])
        assert ug+ub-max(0,ug-cg)-max(0,ub-cb)==int(r['overlap_high'])
    import openpyxl
    for key in ['KICZMU','KICZRU']:
        with (cache/key).open('rb') as f:
            book=openpyxl.load_workbook(f,read_only=True,data_only=True)
            edit=book['editace']
            assert (edit['E2'].value,edit['E3'].value)==(377.3,343)
            if key=='KICZMU':assert book.worksheets[1]['E10'].value==18*343
            book.close()
    with (cache/'KINLCSV').open() as f:
        csvrows=list(csv.reader(f,delimiter=';'))[1:]
        for row,v in zip(csvrows,nl[69:],strict=True):
            assert [int(t.replace('.','')) if t!='en hoger' else '' for t in row[:2]]==[int(v['lower_eur']),int(v['upper_eur']) if v['upper_eur'] else '']
            assert [F(t.replace(',','.').strip('%')) for t in row[2:]]==[F(v['first_pct']),F(v['further_pct'])]
    pdf=subprocess.check_output(['pdftotext','-layout',cache/'KISGGR','-']).decode()
    for i,page in enumerate(pdf.split('\f')[:8]):
        for row in sg[16*i:16*i+16]:
            items=[row[k] for k in ['basic_sgd','additional_max_sgd','minimum_payment_sgd']]
            if items[-1]:
                assert ' '.join('$'+x for x in items) in ' '.join(page.replace(',','').split())
    contents=json.loads((cache/'KIEU').read_text())
    for r in hours:
        offset=108*['Y_LT3','Y3-CSA'].index(r['age'])+12*['EU27_2020','CZ','NL'].index(r['geo'])+int(r['year'])-2014
        for col in ['zero_pct','one_to_29_pct','thirty_plus_pct']:
            assert float(r[col])==contents['value'][str(offset)]
            offset+=36
    print('Matched source margins, Czech workbooks, all 69 Dutch 2027 CSV rows, Singapore levels and Eurostat coordinates.')
