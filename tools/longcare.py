"""Build the working files on social care, discharge and first visits. Run from the repository root."""
from decimal import Decimal as D, ROUND_HALF_UP
from itertools import product
from pathlib import Path
import csv, re, shutil

def save(name,head,rows):
    with open('evidence/lt-'+name+'.csv','w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([head.split(),*rows])

def doc(k):
    return Path('.cache',k+'.txt').read_text().split('\f')

def money(x):
    return D(x).quantize(D('.01'),rounding=ROUND_HALF_UP)

for name in ['czech','home-health','dutch','singapore']:
    shutil.copy('research/longcare/'+name+'.csv','evidence/lt-'+name+'.csv')

# Preserve all service lines. An identifier can cover multiple places.
network=[]
for n,p in enumerate(doc('LTQF3'),1):
    for line in p.splitlines():
        if '§ 40' not in line: continue
        service=re.search(r'služba\s+(\d{7})',line)[1]
        numbers=[D(t.replace(',','.')) for t in re.findall(r'\b[0-9]+,[0-9]+\b',line)]
        assert len(numbers)==8 and numbers[0]==sum(numbers[1:]) and not any(numbers[3:7])
        network.append((n,len(network)+1,service,*numbers[:3],numbers[-1]))
save('staff','pdf_page row service_id direct social_workers social_service_staff other',network)

plan=[]
for n,p in enumerate(doc('LTQF2'),1):
    if n<129:continue
    for line in p.splitlines():
        match=re.match(r'\s*(202[7-9]|203[0-2])\s+(Osobní asistence|Pečovatelská služba|Odlehčovací služby)\s+(.*)',line)
        if not match: continue
        xs=[int(x.replace(' ','')) for x in re.findall(r'\d{1,3} \d{3}',match[3])]
        assert len(xs)==4,line
        plan.append((n,match[1],match[2],*xs,xs[0]-sum(xs[1:])))
save('plan','pdf_page year service total_thousand requested_ch313_thousand regional_thousand municipal_thousand difference_thousand',plan)

# Transcribed main activity, by accounting scope. Do not mix with supplementary activity.
annual=[['LTPP7',16,2024,154284,2849,18,470,168800,225670,126860,9300,2107,3331,693689,45566,77982,556043,6498,9862,4,695955,-2266],
        ['LTPP6',20,2025,166475,2917,20,0,160000,288220,138480,16097,616,4075,776900,42256,87316,629671,7400,10072,4,776719,181]]
save('prague','source page year sales other_income interest drawdown district state city eu_project foundations investment_projects income materials services personnel depreciation other_costs tax costs result',[[k,p,y,*[x*100 for x in xs]] for k,p,y,*xs in annual])
# CPOS income plans. Distinguish the label of the PDF file from the years in its header.
save('cpos','source year status meals other_fees labour_office towns ministry_via_region regional_grants other income expenses',[
    ['LTCPD3',2025,'budget',5500000,9000000,20000,11168000,45290000,1900000,120000,72998000,72998000],
    ['LTCPD1',2026,'budget',6000000,10200000,0,18199704,45378200,2000000,100000,81877904,81877904]])
save('cpos-outlook','year fees towns grants other total payroll other_costs',[
    [2026,16200000,18199704,47378200,100000,81877904,64791290,17086614],
    [2027,16900000,18500000,49000000,0,84400000,66300000,18100000],
    [2028,17200000,19000000,49500000,0,85700000,67500000,18200000]])

# Two complete weeks without a weekday holiday. Each visit is an agreed essential task.
def visits(site,start,minutes):
    def fits(windows):
        return any(a<=start and start+minutes<=b for a,b in windows)
    windows={
      'praha7':([(450,1260)],[(450,1170)]),
      'trutnov':([(420,1200)],[(420,900),(960,1200)]),
      'touskov':([(420,1140)],[(420,1140)])}
    wd,we=windows[site]
    return (10*int(fits(wd)),4*int(fits(we)))

def examples():
    for site,start,d in product(['praha7','trutnov','touskov'],[420,435,465,865,900,910,940,960,1105,1130,1140,1145,1155,1175,1200,1230],[15,20,22,25,30,45,60]):
        wd,we=visits(site,start,d)
        yield (site,start,d,wd,we,14-wd-we)
save('visits','site start_minute minutes weekdays weekends outside',examples())

# All minutes here are eligible time per single task. Existing hours are exact, full hours
# of the same service. Do not use rounded time to decide whether the boundary was crossed.
def fees():
    for prior,n,d,exempt in product([0,60,70,75,79,80,81],[0,1,4,10,14,24,28],[15,20,22,25,30,45,60],[0,1]):
        total=prior*60+n*d
        rate=0 if exempt else (145 if total>4800 else 165)
        due=money(D(total*rate)/60)
        before=prior*(0 if exempt else (145 if prior>80 else 165))
        sold=prior*60+n*((d+4)//5)*5
        rounded=money(D(sold*rate)/60) if not (total<=4800<sold) else ''
        yield prior,n,d,exempt,total,rate,due,before,due-before,rounded
save('fees','prior_hours visits minutes exempt exact_total_minutes rate exact_czk prior_czk change_czk rounded_sensitivity_czk',fees())

# Ten possible starts per quarter with 28 visits each. Lost standby time cannot be reassigned.
def cost():
    for starts,travel,hourly,workers in product([0,5,8,10],[5,15,30],[300,400,550],[1,2]):
        slots=280
        completed=starts*28
        # The second worker rides with the first. Staff time includes the travel allowance.
        labour=D(slots*(25+travel)*workers*hourly)/60
        car=40*completed
        admin=(32+2*starts)*600
        gross=labour+car+admin
        receipts=D(completed*25*165)/60
        yield starts,travel,hourly,workers,completed,money(labour),car,admin,money(gross),money(receipts),money(gross-receipts)
save('reserve','starts travel_minute staff_czk_hour staff_per_visit visits labour_czk vehicle_czk coordination_czk gross_czk fees_czk gap_czk',cost())
print('Staff lines',len(network),'identifiers',len({r[2] for r in network}),'financing rows',len(plan))
