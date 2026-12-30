"""Reconcile quarterly, regional, ticket and stop-level tabulations for the dated edition."""
from decimal import Decimal as D
from collections import Counter,defaultdict
from pathlib import Path
import re,csv,io,zipfile
from datetime import date

def validate(read,raw):
    annual={(int(r['year']),r['series'],r['item']):D(r['value']) for r in read('cz-transport')}
    quarters=read('transport-quarterly')
    assert len(quarters)==8*7 and not any(r['year']=='2026' and r['quarter']=='4' for r in quarters)
    assert round(sum(D(r['value']) for r in quarters if r['source']=='CZMOVE25' and r['series']=='rail_passengers'),1)==annual[2025,'rail_passengers','all']
    for y in range(2020,2026):
        def a(k):return annual[y,'subsidy',k]
        assert a('bus_total')==a('bus_regions')+a('bus_municipal')
        assert a('rail_total')==a('rail_regions')+a('rail_state')
        assert a('total')==a('rail_total')+a('bus_total')
        for s in ('investment','maintenance','SFDI_investment'):
            assert abs(sum(v for (t,c,m),v in annual.items() if y==t and c==s and m!='total')-annual[y,s,'total'])<=D('0.3')
    out=defaultdict(D)
    inbound=defaultdict(D)
    cells=set()
    for r in read('rail-flows'):
        key=r['year'],r['origin'],r['destination']
        assert key not in cells and key[1]!=key[2]
        cells.add(key)
        assert r['departing_thousand']==r['arriving_thousand']
        out[key[:2]]+=D(r['departing_thousand'])
        inbound[key[0],key[2]]+=D(r['arriving_thousand'])
    assert len(cells)==1092
    reg=read('regional-travel')
    total=Counter()
    for r in reg:
        k=r['year'],r['region']
        for values,col in [(out,'rail_out_thousand'),(inbound,'rail_in_thousand')]:
            assert abs(values[k]-D(r[col]))<=D('0.4'),(r,col,values[k])
        total[int(k[0])]+=D(r['rail_within_thousand'])+D(r['rail_out_thousand'])
    assert [annual[t,'rail_passengers','national']-total[t] for t in range(2020,2026)]==list(map(D,'-0.2 -0.1 -740.6 0 0.2 1365.1'.split()))
    for r in read('discounts'):
        unit=D(r['fare_gross_czk'])/4
        increase=unit*(D(r['baseline_singles'])+3*D(r['extra_singles']))
        assert increase==D(r['additional_czk'])==D(r['new_reimbursement'])-D(r['old_reimbursement'])
        if r['czk_per_added_single']:assert D(r['czk_per_added_single'])*D(r['extra_singles'])==increase
    for r in read('bus-balance'):
        values=list(map(int,list(r.values())[1:]))
        assert values[0]==sum(values[1:6])-values[6]+values[7]+values[8]

    # Rebuild the set of feasible direct pairs using origin and time intervals.
    runs=read('pid-direct')
    assert len(runs)==2257
    assert all(r['pickup']==r['dropoff']=='3' and r['vehicle_access']=='1' for r in runs)
    departures=defaultdict(set)
    returns=defaultdict(set)
    def minutes(clock):
        h,m,s=map(int,clock.split(':'))
        assert s==0
        return h*60+m
    for r in runs:
        assert minutes(r['arrive'])>minutes(r['depart'])
        for d in map(int,r['weekdays']):
            if r['direction']=='clinic':departures[d,minutes(r['arrive'])].add(r['origin'])
            else:returns[d,minutes(r['depart'])].add(r['origin'])
    checks=read('pid-sensitivity')
    assert len(checks)==1155
    counts=Counter((r['day'],r['appointment']) for r in read('pid-window') if r['away_minutes'])
    for r in checks:
        d=date.fromisoformat(r['day']).isoweekday()
        at=minutes(r['appointment'])
        a=set().union(*(departures[d,t] for t in range(at-60,at-14)))
        b=set().union(*(returns[d,t] for t in range(at+75,at+76+int(r['max_wait']))))
        assert [len(a),len(b),len(a&b)]==[int(r[k]) for k in ('arrivals','returns','pairs')]
        if r['max_wait']=='60' and at in (480,600,780,900):
            assert counts[r['day'],r['appointment']]==len(a&b)
    print('Rail flows, investment totals, settlement examples and all 1,155 time windows checked.')
    if not raw:return
    contracts=read('transport-contracts')
    assert len(contracts)==5 and len({r['version_id'] for r in contracts})==5
    for r in contracts:
        base=Path('.cache',r['metadata_source'])
        detail=base.with_suffix('.txt').read_text().splitlines()
        assert 'ID smlouvy '+r['registry_id'] in detail
        assert 'ID Verze: '+r['version_id'] in detail
        assert f"Uzavřena {r['version_signed']}, číslo smlouvy {r['reference']}" in detail
        paths=base.with_suffix('.links').read_text()
        assert r['official_record'] in paths and 'Originál '+r['official_attachment'] in paths
    old=Path('.cache/CZYB24.txt').read_text().split(chr(12))
    def values(line):
        return [v.replace(' ','').replace(',','.') for v in re.findall(r'\b\d{1,3}(?: \d{3})*,\d\b',line)]
    for i,region in enumerate(dict.fromkeys(r['region'] for r in reg)):
        block=old[107+3*i].splitlines()
        for col,group in [('rail_within_thousand','within the region by rail'),('rail_out_thousand','Departures')]:
            line=next(t for t in block if group in t and len(values(t))==6)
            assert values(line)[1:]==[r[col] for r in reg if r['region']==region and int(r['year'])<2025]
    with zipfile.ZipFile('.cache/CZGTFS') as z:
        def records(file):return csv.DictReader(io.TextIOWrapper(z.open(file+'.txt'),encoding='utf-8-sig'))
        stops=[r for r in records('stops') if r['stop_name']=='Kladno,u nemocnice']
        assert len(stops)==2 and all(r['wheelchair_boarding']=='2' and not r['parent_station'] for r in stops)
        trips={r['trip'] for r in runs}
        visits=set()
        for row in csv.reader(io.TextIOWrapper(z.open('stop_times.txt'),encoding='utf-8-sig')):
            if row[0] in trips:visits.add((row[0],row[3],row[1],row[2]))
        actual_in={(trip,stop,end) for trip,stop,end,start in visits}
        actual_out={(trip,stop,start) for trip,stop,end,start in visits}
        for r in runs:
            assert (r['trip'],r['board_stop'],r['depart']) in actual_out
            assert (r['trip'],r['alight_stop'],r['arrive']) in actual_in
    timetable=Path('.cache/CZTIM.txt').read_text().splitlines()
    for point,t in [('Zlonice ','9:01'),('Kladno,u nemocnice','9:44'),('Kladno,u nemocnice','12:17'),('Zlonice ','13:00')]:
        assert any(point in l and t in l.split() for l in timetable)
    for k,i,terms in [('NLN25',137,['85.5% 84.4% 86.0%','95.3% 94.5% 95.1%','90.5% 90.3% 91.2%']),
                      ('CZRS25',5,['88,88%','98,67%','99,66%','61,41%']),
                      ('SGRHA',2,['1,980,000 1,610,000']),('SGRHA',4,['6 3 7 5 7 7']),
                      ('SGRHA',6,['99.78% 99.84%'])]:
        content=' '.join(Path('.cache',k+'.txt').read_text().split(chr(12))[i-1].split())
        for s in terms:assert s in content,(k,i,s)
    print('Checked 2024 yearbook, original GTFS stop times, printed timetable and all three rail scorecards.')
