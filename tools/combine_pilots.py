"""Reconcile trial options against the earlier preparatory illustration. Run from repository root."""
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
import csv, sys, itertools
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path('research/sequence')
out.mkdir(parents=True,exist_ok=True)
def load(name):
    with open('evidence/'+name+'.csv') as f:return list(csv.DictReader(f))
def val(name,col,**args):
    rows=[r for r in load(name) if all(r[a]==str(b) for a,b in args.items())]
    assert len(rows)==1,(name,args)
    return D(rows[0][col])
def save(name,head,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([head.split(),*rows])
def money(num):return D(num).quantize(D('.01'),rounding=ROUND_HALF_UP)

# Accounting exercise. Preserve the full published baseline to expose potential overlaps.
plan=sum(D(r['amount_czk']) for r in load('portfolio'))
def base(line):
    r,=[r for r in load('scenario') if r['purpose']==line]
    return D(r['units'])*D(r['czk_per_unit'])
referral=base('Referral coordination')
assert plan==8478270 and referral==780000
rows=[]
def record(key,scope,owner,period,amount,inside,source,test):
    amount,inside=money(amount),money(inside)
    assert amount>=inside>=0
    rows.append((key,scope,owner,period,amount,inside,amount-inside,source,test))
record('baseline','common','several bodies','mixed',plan,0,'19c','Separate staff time from new cash')
trial=dict(improvement_pp=5,per_case_czk=8000,czk_per_hour=650)
assert val('review-care','staff_czk',**trial)==referral
record('screening','offer','health insurers','one trial',val('review-care','total_czk',**trial),referral,'00e06b','Confirm capacity and avoid loss of urgent slots')
home=dict(starts=8,travel_minute=15,staff_czk_hour=400,staff_per_visit=1)
admin=val('lt-reserve','coordination_czk',**home)
gross=val('lt-reserve','gross_czk',**home)
record('handover','offer','region and providers','one quarter',admin,0,'00e06l1f','First essential task on time')
record('reserve','contingent','regional buyer','same quarter',gross,admin,'00e06l1f','Only add after persistent misses and rota check')
record('research','offer','one university','six months',val('science-bridge','total_czk',teams=1,months=6),0,'16r','Open selection and expiry tied to actual decision')
record('childcare','offer','one municipality','12 model months',12*val('care-shifts','additional_czk',loaded_hour=350,cover_pct=20,daily_users=6),0,'00e09f','Recheck 116 paid child-days per model month')
record('maths','conditional','school founders and ministry','one school year',val('school-staff','trial_total',test='maths',pay_increase_pct=0,extra_pct=20,schools=20,periods=2),0,'00e09s1e','Resolve existing 900 hours of cover and name available teachers')
record('appraisals','conditional','six towns','six appraisals',6*(80*750+90000),0,'00e08h1g','Validate overlap with municipal catchment and external advice quote')
record('transfers','conditional','six building offices','300 files',(300*25//60+30)*750,0,'09nl','Sample cannot replace transfer and may overlap local file review')
record('supplier','conditional','Defence','one quarter',val('defence-review','cost_czk',option='sample',assumed_czk_hour=1000),0,'00e10s1g','Only where mandatory review leaves a distinct question')
record('broadcasting','separate','broadcasters and reviewers','one rehearsal',2*20*6000+2*5*10000,0,'18zzzm1f','Check separate independence and authority')
for method in ['staff','machine']:
    record('collection-'+method,'alternative','operator and shops','100 sites for one year',100*val('review-shop','annual_czk',mode=method,daily=100),0,'00e07b','Choose once after freight and safety review')
save('overlap','item track proposed_participants period full_czk already_in_other_row_czk additional_czk chapter release_condition',rows)
def parts(track):
    return sum(r[6] for r in rows if r[1]==track)
offer=parts('offer')
assert offer==2832000
assert parts('contingent')==D('83626.67')
assert parts('alternative')==24750000  # checksum only, mutually exclusive
assert parts('conditional')==3752779
assert sum(r[5] for r in rows)==808800
# Combined gross pressure on several separate budgets. Exclude broadcaster and retailer cases.
print('Original, offers, conditional, discretionary reserve:',plan,offer,parts('conditional'),parts('contingent'))
print('Original plus offers',plan+offer)
print('Including unverified conditional amounts',plan+offer+parts('conditional')+parts('contingent'))

# A change in the realised diagnostic response changes procedures, even at fixed offers.
cases=[]
for gain,price,teams,months,include_reserve in itertools.product([0,2,5,8],[4000,8000,12000],[1,4],[3,6,9],[0,1]):
    tx=val('review-care','total_czk',czk_per_hour=650,improvement_pp=gain,per_case_czk=price)-referral
    assert tx==24*gain*price
    bridge=val('science-bridge','total_czk',teams=teams,months=months)
    support=gross if include_reserve else admin
    add=tx+bridge+support+403200
    cases.append((gain,price,teams,months,include_reserve,tx,bridge,support,403200,add,plan+add))
assert len(cases)==144
save('pressure','gain_pp procedure_czk teams months reserve procedures_czk payroll_czk home_czk childcare_czk extra_czk including_preparation_czk',cases)
print('Incremental range',min(r[-2] for r in cases),max(r[-2] for r in cases))
# Construct an illustrative service calendar, never a treasury payment schedule.
# The same screening and procurement lines are pulled OUT of preparation first.
common=base('Shared procurement (one year)')
unscheduled=plan-common-referral
assert unscheduled==3198270
def calendar(teams,follow):
    for m in range(1,49):
        year=2027+(m-1)//12
        q=1+(m-1)%12//3
        # A first review tests eight discharges in April-June. No reserve in this calendar.
        costs=[common*teams/36 if 7<=m<=18 else 0,
               referral/6 if 7<=m<=12 else 0,
               160000 if 8<=m<=13 else 0,
               9600 if 4<=m<=6 else 0,
               240000 if 7<=m<=12 else 0,
               33600 if 7<=m<=18 else 0]
        if follow and m>=19:
            # One explicit hypothetical renewal from July 2028 for two services alone.
            costs[0]=common*teams/36
            costs[5]=33600
        assert all(D(x)==int(x) for x in costs)
        yield (teams,follow,year,q,1+(m-1)%12,*map(int,costs),sum(costs))
monthly=[r for teams in (1,3) for follow in (0,1) for r in calendar(teams,follow)]
labels='teams renewal year quarter month procurement navigation procedures discharge research childcare scheduled_czk'
save('monthly',labels,monthly)
annual=[]
for (teams,follow,yr),group in itertools.groupby(monthly,lambda r:r[:3]):
    seq=list(group)
    assert len(seq)==12 and [r[4] for r in seq]==list(range(1,13))
    fields=[sum(a) for a in list(zip(*seq))[5:]]
    assert sum(fields[:-1])==fields[-1]
    annual.append([teams,follow,yr,*fields])
save('annual',labels.replace(' quarter month',''),annual)
for t in (1,3):
    for follow in (0,1):
        flows=[r[-1] for r in annual if r[:2]==[t,follow]]
        assert sum(flows)+unscheduled==plan+offer-(3-t)*1500000+follow*30*(125000*t+33600)
        print(t,follow,flows,'plus undated',unscheduled)
# Check the generated output independently of the monthly grouping and scenario selection.
def readback(name):
    with (out/(name+'.csv')).open() as f:return list(csv.DictReader(f))
assert len(readback('pressure'))==144 and len(readback('monthly'))==192
for r in readback('pressure'):
    a,b,c,d,e=map(int,list(r.values())[:5])
    v=24*a*b+c*d*240000+28800+403200+D('83626.67')*e
    assert v==D(r['extra_czk'])==D(r['including_preparation_czk'])-8478270
for r in readback('annual'):
    t,y,yr=map(int,list(r.values())[:3])
    n=6 if yr==2027 else 6+y*6 if yr==2028 else 12*y
    x=n*(125000*t+33600)+(780000+800000+28800+1440000 if yr==2027 else 160000 if yr==2028 else 0)
    assert x==int(r['scheduled_czk'])
print('Matched the 144 combinations and 16 annual totals with independent formulas.')
