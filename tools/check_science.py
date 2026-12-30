"""Independent reconciliations of research inputs, grant records and model totals."""
import csv, io, json, re, sys, zipfile, subprocess
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from functools import lru_cache

cache=Path('.cache')
@lru_cache(None)
def pdf(key):
    return subprocess.check_output(['pdftotext','-q','-layout',cache/key,'-']).decode().split('\f')
def digits(s):
    return ''.join(s.replace(',','.').split())
def validate(read,raw):
    pool=read('science-opjak')
    assert len({r['id_suffix'] for r in pool})==len(pool)==76
    assert Counter(r['decision'] for r in pool)==dict(field=10,general=16,reserve=26,unsuccessful=24)
    assert sum(bool(r['first_score']) for r in pool)==66
    assert sum(bool(r['second_source']) for r in pool)==57
    assert sum(D(r['approved_eligible_czk']) for r in pool if r['august_list']=='1')==D('6920496426.41')
    funded=[r for r in pool if r['decision'] in ('field','general')]
    assert sum(D(r['approved_eligible_czk']) for r in funded)==D('12173563996.37')
    for r in pool:
        if r['combined']:
            assert int(r['combined'])==int(r['first_carried'])+int(r['second_score'])
            assert (r['recommended']=='1')==bool(r['approved_eligible_czk'])
        if raw:
            pid=r['id_suffix']
            line,=[l for l in pdf('ROF')[int(r['final_page'])-1].splitlines() if pid in l and not l.startswith('*')]
            for field in ('requested_czk','approved_eligible_czk'):
                assert r[field] in digits(line)
            assert re.search(r'\s'+(r['final_points'] or '-')+r'\s+'+r['ford']+r'\.',line)
            if r['first_page']:
                p=pdf('RO1')[int(r['first_page'])-1]
                assert pid in p and re.search('Final score +'+r['first_score']+r'\b',p)
            if r['second_page']:
                p=pdf(r['second_source'])[int(r['second_page'])-1]
                assert pid in p
                for text,field in [('1. kroku','first_carried'),('2. kroku','second_score'),('celkový počet','combined')]:
                    assert any(text in l and l.split()[-1]==r[field] for l in p.splitlines()),(r,field)
    sims=read('science-selection')
    assert [int(r['count']) for r in sims]==[26,26,24,25,25,25,25,17]
    for r in sims:
        chosen=({x['id_suffix'] for x in funded}-set(r['out_vs_final'].split()))|set(r['in_vs_final'].split())
        assert len(chosen)==int(r['count'])
        assert sum(D(x['approved_eligible_czk']) for x in pool if x['id_suffix'] in chosen)==D(r['used_czk'])==D(r['budget_czk'])-D(r['left_czk'])
        assert D(r['blocked_czk'])>D(r['left_czk'])
    grants=read('science-erc-cz')
    assert len({r['proposal'] for r in grants})==len(grants)==65
    for i,tot in enumerate([413339425,239034349,148074428,463100339],7):
        batch=[r for r in grants if r['source']=='RX'+str(i)]
        assert sum(D(r['support_czk'] or '0') for r in batch)==tot
        if raw:
            for r in batch:
                line,=[l for l in pdf(r['source'])[int(r['page'])-1].splitlines() if r['proposal'] in l]
                assert r['recognised_czk'] in digits(line) and digits(line).endswith(r['support_czk'])
    assert sum(int(x['estimated_czk']) for x in read('science-staff'))==199200
    for r in read('science-bridge'):
        assert int(r['teams'])*int(r['months'])*240000==int(r['total_czk'])==D(r['stress_czk'])*D('0.8')
    for r in read('science-adoption'):
        assert (600*(15-int(r['assisted_min']))-30*int(r['extra_errors']))*500//60-12000==int(r['value_less_fixed_czk'])
    for sector in ('HES','GOV'):
        total,sub,*regions=[r for r in read('science-employment') if r['sector']==sector]
        assert len(regions)==14
        for key in list(total)[6:]:
            assert sum(int(r[key]) for r in regions)==int(total[key])
    projects=read('science-horizon')
    for s in read('science-horizon-counts'):
        group=[r for r in projects if s['country']==r['country'] and s['year'] in ('all',r['signed_year'])]
        assert len({r['id'] for r in group})==len(group)==int(s['projects'])
        tags=Counter((r['ai_tracker_percent'],r['ai_subject']) for r in group if r['ai_subject'] and r['ai_tracker_percent'])
        assert sum(tags.values())==int(s['both_present'])
        assert tags['100','1']==int(s['ai100_and_subject'])
        assert sum(v for (k,a),v in tags.items() if k=='100')==int(s['ai100'])
        assert sum(v for (k,a),v in tags.items() if a=='1')==int(s['ai_subject'])
    if raw:check_raw(read,projects)
    print('Research checks passed across 76 OP JAK applications, 65 ERC CZ records and',len(projects),'project-country pairs.')
def check_raw(read,projects):
    from lxml import etree
    import openpyxl
    doc=etree.XML(zipfile.ZipFile(cache/'RLLP').read('word/document.xml'))
    contract=digits(''.join(doc.xpath('//*[local-name()="t"]/text()')))
    for r in read('science-ledger'):
        if r['source']=='RLLP':
            if r['measure']!='gap':assert r['amount_czk'] in contract
        else:
            assert r['amount_czk'] in digits(pdf(r['source'])[1 if r['source']=='RH313' else 13])
    assert '31.12.2025' in digits(''.join(pdf('RXSC')))
    assert '34.6%' in pdf('RIMD')[11] and '15,025.4' in pdf('RSP')[3]
    for k in ('RCHG','RCHH'):
        book=openpyxl.load_workbook((cache/k).open('rb'),data_only=True,read_only=True)
        for name,field,places in [('3.1','researcher_hc',2),('3.3','researcher_fte',4),('4.1','total_m_czk',3)]:
            data=list(book[name].values)
            for r in read('science-czech'):
                if r['source']==k:
                    ix=list(map(str,data[2])).index(r['year'])
                    assert round(D(str(data[3][ix])),places)==D(r[field])
    for key in ('RES','RESF','RESH','RAEU'):
        d=json.loads((cache/key).read_text())
        mask={'geo':'country','time':'year','sectperf':'performer','sectfund':'funder','prof_pos':'occupation','unit':'unit','size_emp':'size'}
        indexes=set()
        for row in read('science-europe'):
            if row['source']!=key:continue
            i=0
            for ax,n in zip(d['id'],d['size']):
                pos=d['dimension'][ax]['category']['index']
                i=i*n+(pos[row[mask[ax]]] if ax in mask else pos['E_AI_TANY'] if ax=='indic_is' else 0)
            assert d['value'][str(i)]==float(row['value']) and d.get('status',{}).get(str(i),'')==row['flag']
            indexes.add(i)
        assert len(indexes)==sum(1 for k in d['value'] if key!='RAEU' or int(k)//8%63==d['dimension']['indic_is']['category']['index']['E_AI_TANY'])
    with zipfile.ZipFile(cache/'RECC') as z:
        def dataset(tab):return csv.DictReader(io.TextIOWrapper(z.open(tab+'.csv'),encoding='utf-8-sig'),delimiter=';')
        signed={p['id']:p['ecSignatureDate'][:4] for p in dataset('project') if re.match('202[2345]',p['ecSignatureDate'])}
        roles=Counter()
        euro={}
        for p in dataset('organization'):
            key=p['projectID']
            if key=='101200949':euro[p['name']]=D(p['netEcContribution'])
            if key in signed and p['country'] in ['CZ','NL','SG']:roles[key,p['country']]+=1
        assert euro=={r['institution']:D(r['net_eur']) for r in read('science-nextreason')}
        assert roles=={(r['id'],r['country']):int(r['roles']) for r in projects}
        tracker={p['projectID']:p['ai'] for p in dataset('policyPriorities') if p['ai']}
        vocab=defaultdict(set)
        for p in dataset('euroSciVoc'):vocab[p['projectID']].add(tuple(p['euroSciVocCode'].split('/')[:4]))
        for r in projects:
            pid=r['id']
            assert r['signed_year']==signed[pid] and r['ai_tracker_percent']==tracker.get(pid,'')
            assert r['ai_subject']==(str(int(('','23','47','297') in vocab[pid])) if pid in vocab else '')

if __name__=='__main__':
    def read(key):
        with open('evidence/'+key+'.csv') as f:return list(csv.DictReader(f))
    validate(read,'--raw' in sys.argv)
