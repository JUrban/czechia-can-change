"""Direct PID service at Kladno,u nemocnice. No personal or individual journey records."""
import csv, io, zipfile, sys
from pathlib import Path
from datetime import date,timedelta
from collections import defaultdict

def write(key,fields,rows):
    with open('evidence/'+key+'.csv','w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(fields.split())
        out.writerows(rows)

def seconds(clock):
    h,m,s=map(int,clock.split(':'))
    return (h*60+m)*60+s

def timefmt(second):
    return '%02d:%02d:%02d'%(second//3600,second//60%60,second%60)

dates=[date(2027,1,4)+timedelta(days=n) for n in range(7)]
hub='Kladno,u nemocnice'
def extract():
    z=zipfile.ZipFile('.cache/CZGTFS')
    def data(source):
        return csv.DictReader(io.TextIOWrapper(z.open(source+'.txt'),encoding='utf-8-sig'))
    meta=next(data('feed_info'))
    assert meta['feed_publisher_name']=='ROPID'
    by_date={}
    cal=list(data('calendar'))
    overrides=list(data('calendar_dates'))
    for d in dates:
        key=d.strftime('%Y%m%d')
        assert meta['feed_start_date']<=key<=meta['feed_end_date']
        weekday='monday tuesday wednesday thursday friday saturday sunday'.split()[d.weekday()]
        ids={r['service_id'] for r in cal if r['start_date']<=key<=r['end_date'] and r[weekday]=='1'}
        for r in overrides:
            if r['date']==key:
                assert r['exception_type'] in ('1','2')
                (ids.add if r['exception_type']=='1' else ids.discard)(r['service_id'])
        by_date[key]=ids
    stops={r['stop_id']:r for r in data('stops')}
    names={i:s['stop_name'] for i,s in stops.items()}
    hospitals={i for i,n in names.items() if n==hub}
    assert hospitals=={'U4325Z1','U4325Z2'}
    assert all(stops[i]['wheelchair_boarding']=='2' and not stops[i]['parent_station'] for i in hospitals)
    route_stops=list(data('route_stops'))
    origins=sorted({names[r['stop_id']] for r in route_stops if r['route_id']=='L650'
                    and not names[r['stop_id']].startswith('Kladno,')})
    line650={r['stop_id'] for r in route_stops if r['route_id']=='L650'}
    nodes={n:{stops[s]['asw_node_id'] for s in line650 if names[s]==n} for n in origins}
    assert all(len(group)==1 for group in nodes.values())
    nodes[hub]={'4325'}
    choice=set(origins+[hub])
    keep={i for i,n in names.items() if n in choice and stops[i]['asw_node_id'] in nodes[n]}
    services={r['route_id']:r['route_short_name'] for r in data('routes') if r['route_type']=='3'}
    trips={r['trip_id']:r for r in data('trips') if r['route_id'] in services}
    calls=defaultdict(list)
    # Filter by stop, then trip, so a change of platform or line is never a direct trip.
    t=csv.reader(io.TextIOWrapper(z.open('stop_times.txt'),encoding='utf-8-sig'))
    assert next(t)[:8]=='trip_id arrival_time departure_time stop_id stop_sequence stop_headsign pickup_type drop_off_type'.split()
    for rec in t:
        if rec[3] in keep and rec[0] in trips:
            calls[rec[0]].append((int(rec[4]),rec[3],rec[1],rec[2],rec[6],rec[7]))
    pairs=[]
    for trip,rows in calls.items():
        t=trips[trip]
        if not any(r[1] in hospitals for r in rows):continue
        for seq,i,_,dep,board,_ in rows:
            if board not in ('','0','3'):continue
            for order,j,arr,_,_,alight in rows:
                if order<=seq or alight not in ('','0','3') or (i in hospitals)==(j in hospitals):continue
                origin=j if i in hospitals else i
                days=''.join(str(k+1) for k,ids in enumerate(by_date.values()) if t['service_id'] in ids)
                if not days:continue
                assert seconds(arr)>seconds(dep)
                pairs.append([names[origin],'home' if i in hospitals else 'clinic',days,services[t['route_id']],
                              trip,i,dep,j,arr,board,alight,t['wheelchair_accessible']])
    write('pid-origins','origin',[[name] for name in origins])
    write('pid-direct','origin direction weekdays line trip board_stop depart alight_stop arrive pickup dropoff vehicle_access',sorted(pairs))
    print(len(origins),'origin names,',len(pairs),'service patterns. Extracted routes',sorted({r[3] for r in pairs}))

def assess():
    with open('evidence/pid-direct.csv') as fp:journeys=list(csv.DictReader(fp))
    with open('evidence/pid-origins.csv') as fp:origins=[r['origin'] for r in csv.DictReader(fp)]
    out=[]
    for number,d in enumerate(dates,1):
        for origin in origins:
            runs=[j for j in journeys if j['origin']==origin and str(number) in j['weekdays']]
            inbound=[j for j in runs if j['direction']=='clinic']
            outbound=[j for j in runs if j['direction']=='home']
            for hour in (8,10,13,15):
                start=hour*3600
                arrive=[j for j in inbound if start-3600<=seconds(j['arrive'])<=start-15*60]
                leave=[j for j in outbound if start+75*60<=seconds(j['depart'])<=start+135*60]
                bestin=max(arrive,key=lambda r:seconds(r['depart']),default=None)
                bestout=min(leave,key=lambda r:seconds(r['arrive']),default=None)
                out.append([d.isoformat(),origin,timefmt(start),len(inbound),len(outbound),len(arrive),len(leave),
                            bestin['trip'] if bestin else '',bestout['trip'] if bestout else '',
                            round((seconds(bestout['arrive'])-seconds(bestin['depart']))/60,1) if bestin and bestout else ''])
    write('pid-window','day origin appointment direct_in direct_out in_window out_window latest_start_trip earliest_home_trip away_minutes',out)
    # Vary only the allowed wait after a 60-minute visit and 15-minute walk.
    sensitivity=[]
    for n,d in enumerate(dates,1):
        inbound=defaultdict(list)
        outbound=defaultdict(list)
        for j in journeys:
            if str(n) in j['weekdays']:
                if j['direction']=='clinic':inbound[j['origin']].append(seconds(j['arrive']))
                else:outbound[j['origin']].append(seconds(j['depart']))
        for minute in range(8*60,16*60+1,15):
            for wait in (30,60,62,90,120):
                reachable={o for o in origins if any(15*60<=60*minute-t<=60*60 for t in inbound[o])}
                returned={o for o in origins if any(0<=t-60*(minute+75)<=60*wait for t in outbound[o])}
                sensitivity.append([d.isoformat(),timefmt(minute*60),wait,len(origins),len(reachable),len(returned),len(reachable&returned)])
    write('pid-sensitivity','day appointment max_wait orig_count arrivals returns pairs',sensitivity)
    print(len(out),'scheduled access scenarios')
if __name__=='__main__':
    if '--raw' in sys.argv:extract()
    assess()
