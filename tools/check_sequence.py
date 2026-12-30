"""Verify rebuilds, quarterly cash identities and independently derived annual sums."""
from pathlib import Path
import tempfile,subprocess,sys,csv
from decimal import Decimal as D

def validate(read,raw):
    src=Path('research/sequence')
    with tempfile.TemporaryDirectory() as t:
        for tool in ['combine_pilots','sequence']+(['sequence_health'] if raw else []):
            subprocess.run([sys.executable,'tools/'+tool+'.py',t],check=True,capture_output=True)
        for f in Path(t).glob('*.csv'):
            root=Path('evidence') if f.name.startswith('seq-') else src
            assert (root/f.name).read_bytes()==f.read_bytes(),f.name
        assert len(list(Path(t).glob('*.csv')))==(15 if raw else 11)
    with open(src/'insurers.csv') as f:fund=list(csv.DictReader(f))
    assert len(fund)==16
    for a in (fund[:8],fund[8:]):
        for key in ('income','expense','basic_bank','providers_past_due','providers_not_due'):
            assert abs(sum(D(r[key]) for r in a[:-1])-D(a[-1][key]))<D('.001')
    adjusted=D(fund[-1]['balance'])-D(fund[-1]['providers_past_due'])+D(fund[7]['providers_past_due'])
    assert adjusted==D('-18992838.6301')
    with open(src/'base-years.csv') as f:comparison=list(csv.DictReader(f))
    assert len(comparison)==13
    for r in comparison:
        a,b,c,d,e=map(D,list(r.values())[2:7])
        assert abs((c-a)-d)<D('.000002') and abs((c-b)-e)<D('.000002') and a!=b
    q=read('seq-quarter')
    years=read('seq-years')
    assert (len(years),len(q))==(2304,192)
    for r in years:
        t,renew,lag,gain,price,bridge,y,*v=map(int,r.values())
        n=6 if y==2027 else 6*(1+renew) if y==2028 else 12*renew
        work=4*gain*price
        parts=[125000*t*n,780000*(y==2027),work*{2027:5,2028:1}.get(y,0),
               28800*(y==2027),240000*{2027:min(6,bridge),2028:max(bridge-6,0)}.get(y,0),33600*n]
        paid=work*{2027:5-lag,2028:1+lag}.get(y,0)
        assert v==parts+[sum(parts),paid,sum(parts)+paid-parts[2],work*lag*(y==2027)]
        if (gain,price,bridge)==(5,8000,6):
            subs=[list(map(int,k.values())) for k in q if list(map(int,list(k.values())[:4]))==[t,renew,lag,y]]
            assert len(subs)==4 and [sum(j) for j in list(zip(*subs))[5:-1]]==v[:-1]
            due=work*lag*(y==2028)
            for s in subs:
                due+=s[-4]-s[-2]
                assert due==s[-1]
    macro=read('seq-macro')
    for r in macro:
        a,b,c=r['nov_mf_gdp_bn'],r['balance_minus_june_bp'],r['illustrative_difference_bn']
        if a: assert D(a)*D(b)/10000==D(c)
        else: assert not c
    assert sum(D(r['total_czk']) for r in read('seq-school'))==2576529
    # Catch a table that drifts away from the offline worksheet during editing.
    first=[list(map(int,r.values()))[7:] for r in years if list(map(int,list(r.values())[:6]))==[1,0,1,5,8000,6]]
    assert len(first)==4
    narrow=sum(int(r['value_czk']) for r in read('seq-first'))
    assert narrow==359200 and sum(r[6] for r in first)+narrow==5471200
    for lang in ['e','c']:
        def entry(suffix):
            return Path('manuscript/00'+lang+'01p1'+suffix+'.md').read_text()
        def money(x):
            return f'{x:,}'.replace(',', ' ' if lang=='c' else ',')
        lines=[l for l in entry('b').splitlines() if l.startswith('|')][2:]
        expected=[[money(r[i]) for r in first[:2]] for i in range(7)]
        assert [l.split('|')[2:-1] for l in lines]==expected
        for amt in [first[0][8],first[1][8],narrow,5471200,1903200]:
            assert money(amt) in entry('b')
        lines=[l.split('|')[2:-1] for l in entry('c').splitlines() if l.startswith('|')][2:]
        def money_bn(amount):
            return f'{D(amount)/1000000:.2f}'.replace('-','−').replace('.',',' if lang=='c' else '.')
        assert lines==[[money_bn(r[key]) for r in [fund[7],fund[-1]]] for key in ['income','expense','balance','providers_past_due']]
    if raw:
        def page(k,n):
            return ' '.join(Path('.cache/'+k+'.txt').read_text().split('\f')[n-1].split())
        for k,n,text in [
            ('SEPLAN1',9,'-2.1 -2.6 -2.8 -2.0 -1.6 -1.2'),('SEPLAN1',9,'44.3 45.6 46.9 46.6 46.8 46.6'),
            ('CZ30',12,'8573 8957 9527 10029 10541'),('CZ30',12,'-2.2 -2.8 -3.5 -3.0 -2.9'),
            ('CZ30',12,'44.2 45.8 47.4 49.1 49.7'),('SEEC2',1,'-2.7-3.3-3.3'),('SEEC2',1,'45.947.549.5'),
            ('DEE26',25,'5.4 2.7 2.4 2.2'),('DEE26',25,'12.1 15.2 17.9 20.5'),
            ('SESG12',185,'101,619,500 – – – 17,000,000 22,800,000'),('SESG12',186,'11.0 11.3 11.4 ≤11.4')]:
            assert text in page(k,n),(k,n,text)
        for r in read('seq-funds'):
            for v in list(r.values())[2:6]:assert f'{int(v):,}'.replace(',',' ') in page('SEMU6',68)
    print('Verified funding overlaps, 576 four-year cases, 192 quarters, insurer plans and fiscal scale.')
