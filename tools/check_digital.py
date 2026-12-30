"""Independent checks for municipal procedure codes, households and OP TAK amounts."""
from collections import Counter
import json, io, zipfile, re, warnings
from datetime import datetime
from decimal import Decimal as D
from pathlib import Path
import openpyxl

def validate(read,raw):
    staff=read('digital-staff')
    assert sum(int(x['hours_each'])*int(x['units']) for x in staff)==330
    for r in staff:assert int(r['estimated_czk'])==int(r['rate_czk'])*int(r['hours_each'])*int(r['units'])
    assert sum(int(r['estimated_czk']) for r in staff)==274600
    for r in read('fixed-retail'):
        assert int(r['adsl'])+int(r['vdsl'])==int(r['xdsl'])
        assert sum(int(r[c]) for c in 'xdsl cable ftth_b wll fixed_lte5g other'.split())==int(r['total'])
    assert len(read('coverage-nl'))==13 and len(read('coverage-cz'))==9
    for r in read('coverage-nl')+read('coverage-cz'):
        for field in list(r)[1:]:
            if r[field]:assert 0<=D(r[field])<=100
            else:assert r['area']=='Praha' and 'rural' in field
    for r in read('digital-households'):
        assert abs(100*D(r['phone_only_pct'])/D(r['internet_pct'])-D(r['phone_only_pct_of_connected']))<D('.001')
    for r in read('accessibility'):
        assert sum(int(x) for x in list(r.values())[1:4])==sum(int(x) for x in list(r.values())[4:])
    eu=read('digital-eu')
    assert len(eu)==1003
    assert len({tuple(list(r.values())[:6]) for r in eu})==len(eu)
    for r in eu:assert D(0)<=D(r['pct'])<=D(100)
    steps=read('service-steps')
    assert len(steps)==168
    for key,nsteps,nclient,opening,full,digital in [('DG115',57,14,13,11,48),('DG117',27,17,5,5,10)]:
        d=[r for r in steps if r['source']==key]
        assert len(d)==len(set(r['action'] for r in d))==nsteps
        services={r['service'] for r in d if r['origin']=='iniciovaná klientem'}
        assert len(services)==nclient
        no={r['service'] for r in d if r['digital']=='ne'}
        assert len(services-no)==full
        first=[r for r in d if 'začáteční' in r['phase'] and r['service'] in services]
        assert all(r['actor']=='klient' for r in first) and sum(r['digital']=='ano' for r in first)==opening
        assert sum(r['digital']=='ano' for r in d)==digital
    assert [r['digital'] for r in steps if r['source']=='DG115' and r['service']=='S605']==['ne','ano','ano','ano','ne']
    assert [r['action'] for r in steps if r['source']=='DG117' and r['suitable']!=r['digital']]==['U3793','U3795','U3850','U99436']
    projects=read('broadband-projects')
    assert len(projects)==406
    dates=sorted({p['snapshot'] for p in projects})
    assert len(dates)==7
    base={p['project']:p for p in projects[:58]}
    def money(group,k):return sum(D(p[k]) for p in group)
    for date,lines in zip(dates,[433,433,433,446,447,449,451],strict=True):
        group=[r for r in projects if r['snapshot']==date]
        assert len(set(r['project'] for r in group))==len(group)==58
        assert sum(int(r['rows']) for r in group)==lines
        assert money(group,'eligible')==D('6787059068.91')
        assert money(group,'private')==D('1311035965.21')
        assert money(group,'eu')==D('5476023103.70')
        assert money(group,'total')==D('7923067255.22' if date==dates[-1] else '6787059068.91')
        for r in group:
            assert int(r['last_row'])-int(r['first_row'])+1==int(r['rows'])
            assert all(base[r['project']][k]==r[k] for k in list(r)[4:] if k!='total')
            assert r['status']=='PP30' and not any(r[k] for k in ['actual_start','actual_end',*list(r)[-4:]])
            assert D(r['eligible'])==D(r['eu'])+D(r['private']) and D(r['national_public'])==0
        assert sum(';' in r['nuts3'] for r in group)==4
        assert Counter(round(D(p['eu'])/D(p['eligible'])*100,2) for p in group)=={D(85):40,D(70):18}
    assert sum(D(r['eu'])*int(r['rows']) for r in group)==D('57018999939.64')
    assert sum(r['planned_end']=='2029-06-30' for r in group)==55
    sheet=read('kontrola-pripojeni')
    assert len(sheet)==58
    for a,b in zip(sheet,sorted(group,key=lambda p:(p['planned_end'],p['project'])),strict=True):
        assert list(a.values())[:7]==[b[k] for k in 'project title nuts3 legal_act planned_end eligible eu'.split()]
        assert len(a)==18 and not any(list(a.values())[7:])
    assert sum(int(r['aa_up']) for r in read('register-break')[1:])==11072
    print('Service steps, survey rates, staff costs, grant amounts and 58 review rows checked.')
    if not raw:return
    cache=Path('.cache')
    pages=(cache/'DGWEB.txt').read_text().split('\f')
    for r in read('accessibility'):
        v=list(r.values())
        assert ' '.join(v[:3]+[str(int(v[1])+int(v[2]))]) in ' '.join(pages[16].split())
    for k in ('statement_no','statement_yes','statement_unassessed'):
        assert ' '.join(r[k] for r in read('accessibility')) in ' '.join(pages[29].split())
    # Decode each populated observation from its own flat index, in reverse order.
    expected={(r['source'],r['indicator'],r['unit'],r['group'],r['country'],r['year']):(D(r['pct']),r['flag']) for r in eu}
    for key in {r['source'] for r in eu}:
        data=json.loads((cache/key).read_text())
        labels={k:{i:v for v,i in d['category']['index'].items()} for k,d in data['dimension'].items()}
        for number,value in data['value'].items():
            index=int(number)
            dims={}
            for k,size in reversed(list(zip(data['id'],data['size']))):
                index,pos=divmod(index,size)
                dims[k]=labels[k][pos]
            coord=(key,dims.get('indic_is','HH_ACCESS'),dims['unit'],dims.get('ind_type',dims.get('hhtyp')),dims['geo'],dims['time'])
            if coord in expected:
                assert expected.pop(coord)==(D(str(value)),data.get('status',{}).get(number,''))
    assert not expected
    def load(k,tab,member=None):
        data=(cache/k).read_bytes()
        if member:data=zipfile.ZipFile(io.BytesIO(data)).read(member)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore',UserWarning)
            w=openpyxl.load_workbook(io.BytesIO(data),data_only=True,read_only=True)
        s=w[tab]
        s.reset_dimensions()
        result=list(s.values)
        w.close()
        return result
    for src in {r['source'] for r in steps}:
        t=load(src,'SLUŽBY VS')
        ids={r['action'] for r in steps if r['source']==src}
        assert len(ids)==sum(r[0]=='Identifikátor úkonu:' for r in t if r)
        for p in (r for r in steps if r['source']==src):
            n=int(p['row'])-1
            assert t[n][8]==p['action']
            info={line[0]:line[8] for line in t[n:n+11] if len(line)>8}
            assert info['Je digitální:']==p['digital'] and info['Úkon je vhodný pro digitalizaci:']==p['suitable']
            assert ' | '.join(line[8] for line in t[n:n+10] if len(line)>8 and line[8] in ['začáteční','prostřední','koncová'])==p['phase']
    hh=load('DGSCIX','1.1,2','0620042601t.xlsx')
    for r in read('digital-households'):
        assert all(abs(float(v)-x)<.000051 for v,x in zip(list(r.values())[2:],hh[int(r['row'])-1][2:8],strict=True))
    t=load('DGSCIX','1.6','0620042601t.xlsx')
    for r in read('digital-regions'):
        i=next(i for i in range(6,21) if t[i][0].strip()==r['kraj'])
        j=t[5].index(int(r['centre_year']))
        assert abs(t[i][j]-float(r['computer_pct']))<.000051 and abs(t[i+18][j]-float(r['internet_pct']))<.000051
    s=load('DGIMDA','HH-IND Data Tables')
    for r in read('digital-sg'):
        assert round(100*s[int(r['row'])-1][s[1].index(int(r['year']))],2)==float(r['pct'])
    rates=load('DGCENX','Graf 6')
    for j,r in enumerate(read('social-pricing')):
        p=rates[3].index(r['provider'])+1
        assert rates[4][p]==2025 and int(r['standard_czk'])==rates[5][p] and int(r['special_czk'])==rates[6][p]
    from digital import imda
    sg=' '.join(s.text_content() for s in imda('DGSGT'))
    assert all(t in sg for t in ['1,470,600','1,606,700','90.6%'])
    from register_check import compare
    assert list(compare())==[[p['group'],*map(int,list(p.values())[1:])] for p in read('register-break')]
    print('Checked survey coordinates, catalogue flags, register comparison and household files.')
    from broadband import keys
    # Second path through the workbooks, with openpyxl and exact row locators.
    for src,stamp in keys.items():
        w=openpyxl.load_workbook((cache/src).open('rb'),read_only=True,data_only=True)
        selected=[p for p in projects if p['snapshot']==stamp]
        lookup={i:p for p in selected for i in range(int(p['first_row']),int(p['last_row'])+1)}
        first,last=min(lookup),max(lookup)
        assert len(lookup)==last-first+1
        for i,r in enumerate(w.active.iter_rows(min_row=first,max_row=last,values_only=True),first):
            p=lookup.pop(i)
            assert (p['project'],p['title'],p['status'],p['nuts3'])==(r[7],r[8],r[11],r[21])
            assert p['legal_act']==r[17].date().isoformat() and p['planned_end']==r[19].date().isoformat()
            assert r[18] is r[20] is None and r[31:35]==(None,)*4
            assert all(D(p[k])==D(str(r[j])).quantize(D('.01')) for j,k in enumerate(['total','eligible','eu','national_public','private'],26))
        assert not lookup
        w.close()
    print('Independent spreadsheet check passed for all seven monthly extracts.')
