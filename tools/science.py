"""Comparable spending, research labour, AI use and European project classifications."""
from power import save, sheet, read, num, raw
from itertools import product
from decimal import Decimal as D
from collections import Counter, defaultdict
import io, csv, json, zipfile, re

def europe():
    out=[]
    for key in ('RES','RESF','RESH','RAEU'):
        d=json.loads(read(key))
        axes=[sorted(d['dimension'][i]['category']['index'],key=d['dimension'][i]['category']['index'].get) for i in d['id']]
        for ix,coords in enumerate(product(*axes)):
            bits=dict(zip(d['id'],coords))
            v=d['value'].get(str(ix))
            if v is None:continue
            if key=='RAEU' and bits['indic_is']!='E_AI_TANY': continue
            out.append([key,bits['geo'],bits['time'],bits.get('sectperf',''),bits.get('sectfund',''),bits.get('prof_pos',''),bits.get('size_emp',''),bits['unit'],v,d.get('status',{}).get(str(ix),'')])
    save('science-europe','source country year performer funder occupation size unit value flag',out)
    world=json.loads(read('RBZ'))[1]
    save('science-density','country year fte_per_million',[[r['countryiso3code'],r['date'],r['value']] for r in world if r['value'] is not None and int(r['date'])>=2000])

def staff():
    out=[]
    for key,sector in [('RCHG','GOV'),('RCHH','HES')]:
        w=sheet(key)
        a,b,c=[list(w[s].values) for s in ('3.1','3.3','4.1')]
        for i in range(1,22):
            year=2004+i
            assert year==int(a[2][i])==int(b[2][i])==int(c[2][i])
            out.append([key,year,sector,round(num(a[3][i]),2),round(num(b[3][i]),4)]+[round(num(c[j][i]),3) if isinstance(c[j][i],(int,float)) else '' for j in range(3,9)])
    save('science-czech','source year sector researcher_hc researcher_fte total_m_czk business_cz business_foreign public_cz eu other',out)
    w=sheet('RCHR')
    out=[]
    for k,j,sector in [('1','4a','GOV'),('6','9a','HES')]:
        a,b=[list(w[s].values) for s in (k,j)]
        for idx in [4,6]+list(range(19 if k=='1' else 17,len(a)+1)):
            label,*head=a[idx-1][:5]
            assert label==b[idx][0] and len(head)==4
            head=[0 if v=='-' else int(v) for v in head]
            values=[int(v) if v!='-' else 0 for v in b[idx][1:9]]
            assert sum(values)==head[0],(idx,values,head)
            out.append([sector,k,idx,j,idx+1,label,*head,values[0],values[1],sum(values[2:])])
    save('science-employment','sector staff_sheet row citizenship_sheet citizenship_row group headcount women new_staff new_women cz_citizens sk_citizens other_citizens',out)

def erc():
    z=zipfile.ZipFile(raw/'RECC')
    def data(n):return csv.DictReader(io.TextIOWrapper(z.open(n+'.csv'),encoding='utf-8-sig'),delimiter=';')
    # Legal signature year, including grants subsequently terminated. Roles as in the export.
    projects={r['id']:r for r in data('project') if '2022'<=r['ecSignatureDate'][:4]<='2025'}
    ai={r['projectID']:r['ai'] for r in data('policyPriorities') if r['ai']}
    tag=defaultdict(set)
    for r in data('euroSciVoc'):
        tag[r['projectID']].add(r['euroSciVocCode'])
    agency=[]
    countries=defaultdict(set)
    roles=defaultdict(list)
    for r in data('organization'):
        pid=r['projectID']
        if pid not in projects:continue
        if pid=='101200949':
            agency.append([pid,r['country'],r['name'],r['role'],r['netEcContribution']])
        if r['country'] not in ('CZ','NL','SG'):continue
        countries[pid].add(r['country'])
        roles[pid,r['country']].append(r['role'])
    save('science-nextreason','id country institution role net_eur',agency)
    rows=[]
    for pid in sorted(countries):
        p=projects[pid]
        for c in sorted(countries[pid]):
            vocab=int(any(code=='/23/47/297' or code.startswith('/23/47/297/') for code in tag[pid])) if tag[pid] else ''
            rows.append([pid,p['ecSignatureDate'][:4],p['status'],c,len(roles[pid,c]),int('coordinator' in roles[pid,c]),p['topics'] if re.fullmatch('ERC-20[0-9]{2}-(ADG|STG|COG)',p['topics']) else '',ai.get(pid,''),vocab])
    save('science-horizon','id signed_year status country roles coordinator erc_call ai_tracker_percent ai_subject',rows)
    summary=[]
    for c in ('CZ','NL','SG'):
        for year in ['2022','2023','2024','2025','all']:
            a=[r for r in rows if r[3]==c and (r[1]==year or year=='all')]
            common=[r for r in a if r[-1]!='' and r[-2]!='']
            ercs=[r for r in a if r[6] and r[5]]
            summary.append([c,year,len(a),sum(r[5] for r in a),len(ercs),len(common),sum(r[-2]=='100' for r in common),sum(r[-2]=='40' for r in common),sum(r[-1] for r in common),sum(r[-1] and r[-2]=='100' for r in common)])
            if year=='all':print(summary[-1])
    save('science-horizon-counts','country year projects coordinated erc_coordinated both_present ai100 ai40 ai_subject ai100_and_subject',summary)

if __name__=='__main__':
    europe()
    staff()
    erc()
