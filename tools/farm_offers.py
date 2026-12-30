"""Independent farm-policy exercises. Inputs are in .cache, not in Git."""
import csv, json, hashlib, sys, zipfile
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from openpyxl import load_workbook
from lxml import etree

root=Path(sys.argv[1] if len(sys.argv)>1 else 'research/land')
root.mkdir(parents=True,exist_ok=True)
def write(stem,fields,rows):
    with open(root/(stem+'.csv'),'w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([fields.split(),*rows])
def fmt(v):return D(v).quantize(D('.01'),rounding=ROUND_HALF_UP)
def text(k):return Path('.cache',k+'.txt').read_text()
def metadata():
    for k in ('AGCAP26 AGM26 AGMFERT AGMPHOS AGMFIELD AGVEG AGNT26 AGFRT AGNB27 AGNLOOK '
              'AGSELF AGCPRO2 AGCPRO3 AGSFT AGFTIMG AGFTX AGSL').split():
        d=json.loads(Path('.cache',k+'.meta').read_text())
        assert d['sha256']==hashlib.sha256(Path('.cache',k).read_bytes()).hexdigest()
        yield k,d['date'],d['url'],d['sha256']
write('field-sources','key retrieved url sha256',metadata())

# Gross area arithmetic assuming every hectare eligible and registered. Compare two alternatives.
cz=text('AGCAP26')
for a in ['1 631,69','3 426,29','6 873,79','1 547,14','24,44 CZK/EUR']:assert a in cz
for a in ['€ 171,70','€ 8,16','€ 55,41','€ 200','€ 60']:assert a in text('AGNT26')
def rates(h):
    core=D('1631.69')*h
    supplement=D('3426.29')*min(h,150)
    total=core+supplement
    small=D('6873.79')*min(h,4) if h<=10 else None
    dutch=D('171.70')*h+D('55.41')*min(h,40)
    return [h,*map(fmt,[core,supplement,total,total/h]),
          fmt(small) if small else '',fmt(small-total) if small else '',
          fmt(total+h*D('1547.14')),fmt(dutch),fmt(dutch/h),fmt(h*D('8.16'))]
values=[rates(D(i)) for i in '4 4.16 4.17 5 5.43 5.44 6 10 10.01 20 40 41 100 149 150 151 200 300 500 1000'.split()]
write('area-offers','eligible_ha cz_base_czk cz_topup_czk cz_pair_czk cz_pair_czk_per_ha cz_small_alternative_czk small_minus_pair_czk cz_pair_plus_standard_eco_czk nl_pair_eur nl_pair_eur_per_ha nl_separate_reserve_eur',values)
for h,base,extra,total,average,small,difference,eco,nl,nla,res in values:
    assert abs(base+extra-total)<=D('.01')
    assert abs(total-(h*D('5057.98')-max(h-150,0)*D('3426.29')))<=D('.005')
    assert abs(nl-(h*D('227.11')-max(h-40,0)*D('55.41')))<=D('.005')
    assert bool(small)==(h<=10)
    if small:assert abs(small-total-difference)<=D('.01')
for col in [3,7]:
    first=next(r for r in values if r[5] and r[col]>r[5])
    print('First listed area above small-payment amount',col,first[0])

# MZe draft adjustment. Crop area and coefficients fixed. Never call this an environmental outcome.
source=' '.join(text('AGMFERT').split())
for v in ['16 800','20,4','15,1','2 448','74,18','49,7 kg N/ha','navrhovanou hranici 20 %']:assert v in source,v
def loss(actual,threshold):
    crops=[(60,D('7.00'),actual,D('20.4')),(40,D('6.00'),D('5.40'),D('15.1'))]
    raw=sum(ha*y*factor for ha,reference,y,factor in crops)
    deduction=sum(ha*(reference-y)*factor for ha,reference,y,factor in crops
                  if 100*(reference-y)>=threshold*reference)
    balance=(16800-raw)/100
    adjusted=balance-D(deduction)/100
    return [actual,threshold,fmt(raw),fmt(deduction),fmt(balance),fmt(adjusted),int(adjusted<=60)]
cases=[loss(D(value),cut) for value in ['4.90','4.91','5.00','5.59','5.60','5.61','6.00','6.20','7.00'] for cut in [20,30]]
assert cases[4][3:]==[2448,D('74.18'),D('49.70'),1] and cases[5][-1]==0
write('drought','wheat_tonnes_ha threshold_pct removed_kg deduction_kg raw_kg_ha assessed_kg_ha within_60',cases)

# CZSO table 3 from 2016 through 2025, no interest in an unweighted composite.
method=etree.fromstring(zipfile.ZipFile('.cache/AGCPRO3').read('word/document.xml'))
assert 'podílem tuzemské výroby a tuzemské spotřeby' in ''.join(method.itertext())
with open('.cache/AGSELF','rb') as f:
    book=load_workbook(f,data_only=True,read_only=True)
    data=list(book.worksheets[0].values)
years=list(range(2016,2026))
assert list(data[3][4:14])==years
out=[]
for n in range(5,21):
    r=data[n-1]
    assert r[3]=='%'
    for y,v in zip(years,r[4:14],strict=True):
        assert v>0
        out.append([n,r[1].strip(),' '.join(r[14].split()),y,fmt(str(v))])
write('supply','source_row czech english year output_to_consumption_pct',out)
assert len(out)==160
# SFA example is synthetic. No real business or claim.
assert 'at least 15%' in text('AGSFT')
with open('.cache/AGFTX','rb') as f:
    p=load_workbook(f,data_only=True,read_only=True)
    headers=next(p.worksheets[0].values)
    assert 'SGD' in headers[10] and 'Volume' in headers[12]
calc=[]
for local in [10,15,20]:
    for ratio in [D('0.5'),D('1'),D('1.5'),D('2')]:
        local_bill=ratio*local
        bill=local_bill+100-local
        share=100*local_bill/bill
        calc.append([local,100-local,ratio,fmt(bill),fmt(share),int(share>=15)])
write('orders','local_kg imported_kg local_unit_cost_sgd total_sgd local_value_pct value_at_least_15pct',calc)
print('Rows:',len(values),len(cases),len(out),len(calc))

# RVO 2027 examples hold other conditions fixed. No proration is assumed.
assert '€ 95 per subsidiabele hectare' in text('AGNLOOK') and '€ 197.000.000' in text('AGFRT')
payments=[]
for x in [59,60,95,99,100,199,200,215]:
    award=max(k for k in (0,60,100,200) if k<=x)
    new=min(200,x)
    payments.append([x,award,new,(new-award)*100])
write('eco-steps','eco_value_eur_ha previous_medal_eur_ha new_before_proration_eur_ha difference_100ha_eur',payments)
assert payments[2]==[95,60,95,3500]
