"""Independent checks for the event registers, grant ceilings and cash scenarios."""
import subprocess as sp
from collections import Counter
import datetime as dt
import csv
def moment(s):return dt.datetime.strptime(s,'%d.%m.%Y %H:%M')
def validate(read,raw):
    lines=read('flood-declarations')
    peaks=read('flood-peaks')
    pairs=read('flood-pairs')
    assert len(lines)==len(set((r['page'],r['line']) for r in lines))==626
    assert Counter(r['timing'] for r in lines)=={'complete':602,'missing time':16,'year':7,'month':1}
    flags=read('kontrola-spa')
    assert [r['vyhlaseni'] for r in flags]==[r['declared'] for r in lines if not r['minutes']]
    for r in lines:
        if r['timing']=='complete':
            assert int(r['minutes'])*60==(moment(r['withdrawn'])-moment(r['declared'])).total_seconds()>0
        else:assert not r['minutes']
    for region in read('flood-coverage'):
        g=[r for r in lines if region['region'] in ('all',r['region'])]
        assert list(map(int,list(region.values())[1:]))==[len(g),*[sum(r['stage']==k for r in g) for k in '23'],
            sum('extr' in r['printed_spa'].lower() for r in g),sum('**' in r['water'] for r in g),
            *[sum(r['scope']==k for r in g) for k in ('local','district','region','repeated')],
            *[sum(r['timing']==k for r in g) for k in ('complete','missing time','year','month','order')]]
    assert len(peaks)==326
    assert sum(r['reached_spa'].startswith('3') for r in peaks)==186
    linked=[]
    for r in lines:
        options=[q for q in peaks if (q['water'],q['profile'])==(r['water'],r['location'])]
        if len(options)!=1 or r['scope']!='local':continue
        p=options[0]
        delta=int((moment(p['peak_cet'])-moment(r['declared'])).total_seconds()/60)
        if moment(r['declared']).year != 2024:delta=None
        linked.append([r['page'],r['line'],r['orp'],r['location'],r['water'],r['printed_spa'],r['declared'],p['page'],p['station'],p['reached_spa'],p['peak_cet'],str(delta) if delta is not None else '',str(delta+60) if delta is not None else ''])
    assert linked==[list(r.values()) for r in pairs] and len(pairs)==82
    group=[r for r in pairs if r['declared_spa'].startswith('III')]
    assert (len(group),len({r['station'] for r in group}))==(40,38)
    assert [sum(int(r[k])<t for r in group) for k in ('if_declared_cet_min','if_declared_cest_min') for t in (0,180)]==[2,12,1,9]
    projects=read('flood-recovery')
    assert len(projects)==len({r['application'] for r in projects})==596
    assert len({(r['applicant'],r['title']) for r in projects})==596
    yes=[r for r in projects if r['sheet']=='doporučené']
    assert len(yes)==593 and len(set(r['applicant'] for r in yes))==150
    assert sum(int(r['requested_czk']) for r in yes)==11788239581
    assert sum(int(r['requested_czk']) for r in projects if r not in yes)==23973897
    assert [r['application'] for r in projects if int(r['requested_czk']) not in range(100000,500000001)]==[r['application'] for r in projects if r['outside_range']=='1']==['142166']
    for key in ('applicant','region'):
        total=0
        for line in read('flood-'+key):
            g=[int(r['requested_czk']) for r in projects if (r['sheet'],r[key])==(line['sheet'],line[key])]
            assert [len(g),sum(g),max(g)]==list(map(int,list(line.values())[2:]))
            total+=len(g)
        assert total==596
    versions=read('flood-call')
    assert [int(r['allocation_czk']) for r in versions]==[5000000000]*2+[6000000000]*7
    assert [r['intake_until'] for r in versions]==['2025-12-31']*6+['2026-12-31']*2+['2026-10-07']
    assert sum(int(r['estimated_czk']) for r in read('flood-staff'))==181800
    for r in read('flood-threshold'):
        pop,rate,cap,budget,own,qualifies,base,local=map(int,r.values())
        assert (rate,cap)=={3000:(90,100),3001:(80,95),10001:(70,90)}[pop]
        assert qualifies==(own*4>budget) and own==20000000-base==local-2000000 and base==rate*200000
    for r in read('flood-cash'):
        pop,rate,lag,peak,final,extra=map(int,r.values())
        cash=[int(q['cumulative_outflow_czk']) for q in read('flood-month') if q['population']==str(pop) and int(q['lag_months'])==lag]
        assert len(cash)==11+lag
        for m,v in enumerate(cash):
            assert v==2000000+sum(5000000*(m>=t)-50000*rate*(m>=t+lag) for t in [1,4,7,10])
        assert peak==max(cash) and cash[-1]==final and extra==peak-final
    impact=read('flood-impact')
    assert sum(int(x['estimate_czk']) for x in impact)==58891842000
    assert sum(int(x['municipalities']) for x in impact)==578
    history=read('flood-history')
    assert [sum(int(r[k] or 0) for r in history) for k in list(history[0])[1:]]==[578,141,188,111,166,114,357,72,355,51]
    for r in history:
        n=int(r['in_2024'])
        for cut,a,b in [(7,'at_least_one','at_least_two'),(6,'one_post_1997','two_post_1997')]:
            c=[int(v) for v in list(r.values())[2:cut] if v]
            assert int(r[a])==max(c)
            # If at most m places are repeated, can the remaining counts fit in n-m singletons?
            assert int(r[b])==next(m for m in range(n+1) if sum(max(0,x-m) for x in c)<=n-m)
    assert sum(int(r['requested_czk']) for r in yes if r['applicant']=='Obec Zátor')==70215324
    assert sum(int(r['requested_czk']) for r in yes if r['application'] in ('142280','145651'))==31181643
    if raw:
        import openpyxl
        def pdf(k,a,b):
            return sp.check_output(['pdftotext','-layout','-f',str(a),'-l',str(b),'.cache/'+k,'-']).decode().split('\f')
        compact=lambda s:''.join(s.split())
        text={start+i:compact(page) for start,end in [(54,61),(578,588)] for i,page in enumerate(pdf('F24',start,end))}
        for i,k in [(288,'flood-impact'),(289,'flood-places'),(406,'flood-history')]:
            page=compact(pdf('F24',i,i)[0])
            for r in read(k):
                if i==406:line=''.join(list(r.values())[:7])
                elif i==289:line=r['place']+r['estimate_czk'][:-3]+r['orp']+r['region']
                else:line=r['territory']+r['municipalities']+r['estimate_czk'][:-3]
                assert compact(line) in page,line
        shifted=[]
        for r in lines:
            page=text[int(r['page'])]
            dates=compact(r['declared']+r['withdrawn'])
            assert dates in page
            if dates+compact(r['printed_spa']) not in page:
                shifted.append((r['page'],r['line']))
        # Two stage labels print on the preceding baseline in Poppler.
        assert shifted==[('578','13'),('579','46')]
        for r in peaks:
            page=text[int(r['page'])]
            start=page.index(r['station'])
            assert compact(r['peak_cet']+r['level_cm']+r['flow_m3_s']) in page[start:start+154]
        book=openpyxl.load_workbook(open('.cache/FZL','rb'),read_only=True,data_only=True)
        for s in book:
            a=[[str(v) for v in row[:6]] for row in s.iter_rows(min_row=3,values_only=True) if row[1]]
            assert a==[list(r.values())[2:8] for r in projects if r['sheet']==s.title]
        for r in versions:
            text=compact(''.join(pdf(r['source'],1,10)))
            assert r['allocation_czk']+'Kč' in text and '500mil.Kč' in text
        book.close()
    print('Flood reconstruction, grants and cash scenarios checked.', 'With original inputs.' if raw else '')
