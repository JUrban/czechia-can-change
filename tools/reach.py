"""Conditional scale calculations. Run in repository root. No person data."""
import csv
from decimal import Decimal as D, ROUND_HALF_UP
from math import fsum
from pathlib import Path
from lxml import html

root=Path('evidence')

def save(name,fields,rows):
    with (root/('reach-'+name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)

def read(name):
    with (root/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def census(key,stop):
    doc=html.fromstring(Path('.cache/'+key).read_text('cp1250'))
    rows=[[' '.join(c.text_content().split()) for c in r.xpath('./td|./th')] for r in doc.xpath('//table')[1].xpath('.//tr')]
    assert rows[2][-5]=='6.'
    for i in range(4,stop,2):
        name=rows[i][-15 if key=='OFC31' else -14]
        n,sp=(int(r[-5]) for r in rows[i:i+2])
        yield [key,i+1,name,n,sp,n-sp]

def crowns(d):
    return int(d.quantize(D('1'),rounding=ROUND_HALF_UP))

def schools():
    full=D(55280)*12*D('1.338')
    for n in [20,200,1000,4698,4928,5320]:
        for reserve in [0,20,40]:
            fte=D(n)*2*(100+reserve)/2200
            wage=crowns(fte*full)
            yield [n,reserve,round(fte,3),wage,n*20000,wage+n*20000]

def binomial(n,p):
    # Relative mass from the mode in both directions. No factorials or small powers.
    m=int((n+1)*p)
    a=[0.]*(n+1)
    a[m]=1.
    for j in range(m,n):
        a[j+1]=a[j]*(n-j)/(j+1)*p/(1-p)
    for j in range(m,0,-1):
        a[j-1]=a[j]*j/(n-j+1)*(1-p)/p
    t=fsum(a)
    return [v/t for v in a]

def threshold():
    n=2400
    for p in [.50,.60,.70]:
        a=binomial(n,p)
        for gain in [0,2,3,4,5,6,8]:
            b=binomial(n,p+gain/100)
            tail=[0.]*(n+2)
            for i in range(n,-1,-1):
                tail[i]=tail[i+1]+b[i]
            for minimum in [78,120]:
                hit=fsum(v*tail[min(i+minimum,n+1)] for i,v in enumerate(a))
                yield [int(100*p),gain,n,minimum,f'{hit:.8f}']

def screening(nat):
    for n in (2400,nat):
        for gain in (0,2,3,4,5,6,8):
            extra=D(gain)*n/100
            for wage,exam in [(650,8000),(850,12000)]:
                service=D(n)*wage/2
                cost=service+exam*extra
                yield [n,gain,wage,exam,extra,service,extra*exam,cost,crowns(cost/extra) if extra else '']

def admissions():
    for r in read('school-choices'):
        if [r[k] for k in ('round','area','route','founder_code','sample')]!=['1','CZ010','GY4','7','1']:
            continue
        p,f,a=map(int,(r['places'],r['first'],r['admitted']))
        yield [r['id_sof'],p,f,a,p-a,max(0,p-a),max(0,a-p),int(f<p)]

def housing():
    for units in (120,500,1000,4722):
        for price in (1800000,2700000,3600000):
            yield [units,price,units*price,units*price//4,units*45000]

def build():
    save('classes','key row label grade6 special other',[*census('OFC31',34),*census('OFC32',18)])
    save('maths','classes reserve_pct fte payroll_czk local_czk combined_czk',schools())
    save('prague','id_sof places first admitted net below above first_below',admissions())
    nat=next(int(r['positive']) for r in read('screening-followup') if r['code']=='CZ' and r['year']=='2024')
    save('screen','offers points hourly exam extra help_czk procedures_czk total_czk per_extra_czk',screening(nat))
    save('rule','usual_pct true_points arm minimum_extra hit_probability',threshold())
    save('repair','units czk_per_unit works_czk annual_4y_czk annual_operation_renewal_czk',housing())

if __name__=='__main__':
    build()
