"""Facing tables for municipal waste. Keep source totals and preserve missing cells."""
from collections import Counter, defaultdict
from decimal import Decimal as D, ROUND_CEILING
from power import raw,sheet,save

from lxml import html
import re,json

def num(x):return int(''.join(x.split()))
def ostrava():
    doc=html.fromstring((raw/'MAOO1').read_text())
    tables=[[[' '.join(c.text_content().split()) for c in r.xpath('./td|./th')] for r in t.xpath('.//tr')] for t in doc.xpath('//table')]
    assert len(tables)==52
    annual=[]; detail=[];checks=[]
    fee_line={2022:131172,2023:124362,2024:156093,2025:154003}
    for y in range(2022,2026):
        base=(2025-y)*13
        t=tables[base:base+13]
        qty,expense,income,info=t[:4]
        treatment,costs,receipts=t[9],t[10],t[12]
        assert qty[0][1]=='Produkce v t' and info[0][0]=='Počet obyvatel'
        assert 'SKO' in treatment[3][0] and 'Objemný' in expense[3][0] and 'EKO-KOM' in receipts[4][0]
        for j in [0,1,2,9,10,12]:
            for n,row in enumerate(t[j][1:],1):
                for i,x in enumerate(row[1:],1):
                    if x:detail.append([y,base+j+1,n+1,row[0],i+1,t[j][0][i],x])
        def test(title,one,two,unit='Kč'):
            if one!=two:checks.append([y,title,one,two,one-two,unit,'',''])
        def end(rows):
            j=next(i for i,r in enumerate(rows) if 'CELK' in r[0])
            return num(rows[j][1]),sum(num(r[1]) for r in rows[1:j])
        for r,name,u in [(qty,'Součet produkce','t'),(expense,'Součet nákladů v přehledu','Kč'),(income,'Součet příjmů v přehledu','Kč'),(receipts,'Součet příjmů v detailu','Kč')]:
            total,parts=end(r);test(name,total,parts,u)
        test('Náklady v přehledu a v detailu',end(expense)[0],num(costs[-1][3]))
        test('Objemný odpad v přehledu a v detailu',num(expense[3][1]),num(costs[9][3]))
        test('Příjmy v přehledu a v detailu',end(income)[0],end(receipts)[0])
        test('Poplatky občanů v přehledu a v detailu',num(income[1][1]),num(receipts[1][1]))
        test('Poplatky v přehledu a položka 1345 v tis. Kč po přepočtu',num(income[1][1]),fee_line[y]*1000)
        test('Směsný odpad v produkci a v tabulce odstranění',num(qty[1][1]),num(treatment[3][1]),'t')
        test('Objemný odpad v produkci a v tabulce odstranění',num(qty[6][1]),num(treatment[4][1]),'t')
        test('Směsný odpad na osobu v detailu a přepočet',num(costs[8][4]),round(num(costs[8][3])/num(info[0][1])),'Kč/os.')
        line='MAFT'+str(y)[2:] if y<2024 else 'MAFR'+str(y)[2:]
        annual.append([y,line,num(info[0][1]),num(receipts[-1][1]),*map(lambda r:num(r[1]),qty[1:12]),
                       qty[-1][1].split()[0].replace(',','.'),num(treatment[3][1]),num(treatment[4][1]),
                       end(expense)[0],num(costs[-1][3]),end(income)[0],end(receipts)[0],end(receipts)[1],num(income[1][1]),
                       num(receipts[1][1]),fee_line[y],num(receipts[4][1]),num(costs[-1][3])-end(receipts)[0]])
    save('waste-ostrava','year account_source people fee_czk mixed_t glass_t mixed_pack_t paper_t metals_t bulky_t hazardous_t green_t construction_t other_t reported_t share_pct disposal_mixed_t disposal_bulky_t expense_summary expense_detail income_summary income_detail income_items fee_summary fee_detail budget_1345_k ekokom detail_difference',annual)
    save('waste-entries','year table_number row label column heading printed',detail)
    save('kontrola-odpadu','rok porovnani prvni druha rozdil jednotka overeno vysvetleni',checks)

def funding(pop,net,payer,vat):
    eligible=net if payer else net*(1+vat)
    ceiling=50000+pop*2
    exact=min(ceiling,eligible/2)
    return eligible,ceiling,exact,D(exact).to_integral_value(rounding=ROUND_CEILING)

def study():
    b=sheet('MAXIX')
    all_rows=list(b['seznam_obci'].iter_rows(min_row=6,values_only=True))
    b.close()
    counts=Counter(r[0] for r in all_rows if r[0])
    rows=[]
    for i,(ico,name,_,pop) in enumerate(all_rows,6):
        if not ico:continue
        if not pop or counts[ico]!=1:
            assert ico=='60162694' and pop==0
            continue
        assert re.fullmatch(r'\d{8}',ico) and pop>0
        rows.append([i,ico,name.strip(),pop,50000+2*pop])
    assert len(rows)==6254
    save('waste-municipalities','row ico name people population_limit_czk',rows)
    tests=[]
    for people in [16,1141,5000,35000,280853,1407084]:
        for net in [50000,90101,100000,120000,190000,3000000]:
            for payer in [0,1]:
                for vat in ['0','0.21']:
                    tests.append([people,net,payer,vat,*funding(people,D(net),payer,D(vat))])
    save('waste-funding','people net_czk payer vat_rate eligible_czk population_limit_czk lower_czk request_czk',tests)

def get(k):return json.loads((raw/k).read_text(),parse_float=D)['value']
def netherlands():
    names={r['Identifier']:r['Title'] for r in get('MADNC')}
    groups={x['Identifier']:x['DimensionGroupId'] for x in get('MADRA')}
    panel=[]; flows=[]; stats=[]
    cols=['A025448','A025450','A025451','A025452','A025454','A025467','A025455','A025457','A025458','A025461','A025488']
    for y in [23,24,25]:
        first=defaultdict(dict); second=defaultdict(dict)
        for k,table in [('MADN',first),('MADR',second)]:
            for a in get(k+str(y)):
                assert a['Perioden']==f'20{y}JJ00' and a['RegioS'].startswith('GM')
                op=a['Afvalsoort']
                if k=='MADR' and a['Measure']!='A025448_2':continue
                if k=='MADN' and op not in cols:continue
                assert a['ValueAttribute'] in ('None','Impossible') and (a['Value']==None)==(a['ValueAttribute']=='Impossible')
                rec=table[a['RegioS']]
                assert op not in rec
                rec[op]=a['Value']
        for municipality,r in sorted(first.items()):
            if r.get(cols[0]) is None:continue
            panel.append([2000+y,municipality,names[municipality],*[r.get(key) for key in cols]])
        for municipality,r in sorted(second.items()):
            assert set(r)==set(groups) or (y==23 and r=={'A053334':None})
            r={k:r.get(k) for k in groups}
            parts=[[r[z] for z in groups if groups[z]==i] for i in ['1','2','3']]
            complete=None not in r.values()
            a,b,c=[sum(g) if None not in g else None for g in parts]
            flows.append([2000+y,municipality,names[municipality],int(complete),a,b,c,a-b-c if complete else None,
                          r['A025489'],r['A025492'],r['A053334']])
        g=[r for r in flows if r[0]==2000+y]
        good=[r for r in g if r[3] and r[4]>0]
        stats.append([2000+y,len([r for r in panel if r[0]==2000+y]),len(g),sum(r[3] for r in g),len(good),
                      *[sum(r[j] for r in good) if good else None for j in [4,5,6,7]],sum(abs(r[7])>1 for r in good) if good else None])
    save('waste-nl','year code name total residual bulky_residual renovation gft bulky_garden paper glass plastic_pack pmd final',panel)
    save('waste-sorting','year code name numeric input_t recovered_t burn_t difference_t plastic_pack_t drinks_cartons_t unknown_fraction_t',flows)
    save('waste-sorting-summary','year with_collection with_rows numeric numeric_positive input_t recovered_t burn_t difference_t above_one_t',stats)

def staff():
    plan=[['Four collection rounds',4,10,650],['Two contractor reviews',2,14,950],['Town finance',2,12,800],
          ['Resident support',2,8,650],['Independent checks',1,12,950]]
    save('waste-staff','activity units hours_each assumed_czk_hour estimated_czk',[r+[r[1]*r[2]*r[3]] for r in plan])

if __name__=='__main__':
    ostrava()
    study()
    netherlands()
    staff()
