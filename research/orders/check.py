"""Independent counts for two OP TAK voucher calls. No personal data in the extract."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
import hashlib
import argparse
import re

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / '.cache'
CALLS = ('23_009','24_043')
FIELDS = ['call','basis','observed','under_490','490_to_lt500','500_to_lt510','510_to_lt740',
          '740_to_lt750','at_750','gt750_to_760','over_760','czk','eu_czk']
BINS = (490000,500000,510000,740000,750000,760000)


def bin_index(x):
    for i,limit in enumerate(BINS):
        if x < limit:
            return i if i<5 else 6
        if limit==750000 and x==limit:
            return 5
    return 6 if x==760000 else 7


def source_rows(awards):
    from openpyxl import load_workbook
    # Include every row in both full project-code ranges. Match by code only.
    with (CACHE/'DGDEC').open('rb') as f:
        book=load_workbook(f,read_only=True,data_only=True)
        assert book.sheetnames==['Sheet1']
        for n,r in enumerate(book.active.values,1):
            if n==4:
                assert r[7]=='Registrační číslo projektu' and r[14]=='IČ příjemce'
                assert 'právních aktech celkové způsobilé' in r[27]
                assert 'žádostech o platbu celkové způsobilé' in r[31]
                assert 'příspěvek Unie' in r[28] and 'příspěvek Unie' in r[32]
                assert 'hodnota veřejné zakázky' in r[45] and 'Cena veřejné zakázky' in r[46]
            if n>5 and r[7] and r[14] and r[27]:
                # Compare the first act dates in each call with other projects in the workbook.
                # Project keys can repeat for several procurement records.
                key=str(r[14])
                if key.isdigit() and len(key)==8:
                    other=(r[17],r[1])
                    assert awards[key].setdefault(r[7],other)==other
            for k in CALLS:
                if str(r[7]).startswith('CZ.01.01.01/05/'+k+'/'):
                    yield k,n,r
        assert n==50905


PORTFOLIO=['sample','recipients','any','pre','prior_ids','between_ids','later_ids',
           'prior','between','later','ties','optak']


def compute():
    awards=defaultdict(dict)
    all_rows=list(source_rows(awards))
    assert len(set(r[7] for k,n,r in all_rows))==len(all_rows)==811
    assert all(len(str(r[14]))==8 for k,n,r in all_rows)
    by_firm={}
    output=[]
    for call,bounds in zip(CALLS,[(1308,1702),(1814,2229)]):
        records={n:r for k,n,r in all_rows if k==call}
        assert sorted(records)==list(range(bounds[0],bounds[1]+1))
        by_firm[call]={}
        for label,j in [('all',None),('act',27),('claim',31),('closed',31)]:
            data=[r for r in records.values() if j is None or
                  (r[j] is not None and (label!='closed' or r[11] in ('PP41','PP42')))]
            by_firm[call][label]={r[14] for r in data}
            if label=='all':
                print(call,'observed statuses',Counter(r[11] for r in data))
                continue
            assert all(r[j+1] is not None for r in data)
            vals=[D(str(r[j])) for r in data]
            eu=[D(str(r[j+1])) for r in data]
            for x,y in zip(vals,eu):
                assert min(abs(y-x*D(f)) for f in (['.75'] if call=='24_043' else ['.50','.75'])) <= D('.01')
            bins=Counter(map(bin_index,vals))
            output.append([call,label,len(data)]+[bins[i] for i in range(8)]+[sum(vals),sum(eu)])
            if call=='24_043' and label=='closed':
                assert sum(min(x/2,250000) for x in vals)==D('39303286.82')
                assert sum(eu)==D('84917510.07')
        # Reconcile the same project in two columns. A claim is not a new independent observation.
        lo,hi=(490000,500000) if call=='23_009' else (740000,750000)
        def inside(x):
            return x is not None and (lo<=x<hi if call=='23_009' else lo<=x<=hi)
        band=[r for r in records.values() if inside(r[27])]
        overlap=(len(band), len({r[14] for r in band}), sum(r[31] is not None for r in band),
                 sum(inside(r[31]) for r in band))
        assert overlap==((173,165,172,166) if call=='23_009' else (108,105,42,41))
        print('Projects, recipients, with claim, within same band',call,overlap)
        if call=='24_043':
            listed=[r for r in records.values() if r[36]]
            assert len(listed)==12 and sum(r[47] is not None for r in listed)==1
            assert sum(r[27]!=r[46] for r in listed)==4
            assert sum(r[27]>750000 for r in records.values() if r[27] is not None)==52
            assert [records[1965][j] for j in (27,45,46)]==[1995000,2700000,2725500]
            assert [records[1927][j] for j in (27,45,46,47)]==[1967000,2000000,1967000,1967000]
    paired=defaultdict(lambda: [[],[]])
    for call,n,r in all_rows:
        if r[27] is not None:
            paired[r[14]][CALLS.index(call)].append(r)
    singles=[(a[0],b[0]) for a,b in paired.values() if len(a)==len(b)==1]
    assert len(singles)==82 and all(a[17]<b[17] for a,b in singles)
    assert sum(a[21]==b[21] for a,b in singles)==80

    def group(r):
        x=r[27]
        return 'L' if 490000<=x<500000 else 'H' if 740000<=x<=750000 else 'O'

    transitions=Counter((group(a),group(b)) for a,b in singles)
    assert transitions=={('L','L'):5,('L','H'):9,('L','O'):23,('O','L'):3,('O','H'):5,('O','O'):37}
    done=[pair for pair in singles if all(r[11] in ('PP41','PP42') for r in pair)]
    assert len(done)==44
    assert [sum(group(pair[j])==k for pair in done) for j in (0,1) for k in ('L','H')]==[19,0,6,7]
    print('Same-recipient comparison',len(singles),'both closed',len(done),'transition counts',transitions)
    a,b=by_firm.values()
    for label in a:
        sizes=(len(a[label]),len(b[label]),len(a[label]&b[label]))
        print('Distinct recipient numbers, II, IV, both',label,sizes)
        if label=='all': assert sizes==(365,382,110)
        if label=='closed': assert sizes==(336,174,59)
    # Use the same signed-act condition as in the paired comparison. Do not select by title.
    common={str(k) for k,(a,b) in paired.items() if a and b}
    assert len(common)==100
    profiles=[]
    for group,ids in [('both_calls',common),('one_per_call',{str(a[14]) for a,b in singles})]:
        stats=Counter()
        for key in ids:
            all_acts=awards[key]
            dates=[[d for name,(d,p) in all_acts.items() if name.startswith('CZ.01.01.01/05/'+c+'/')] for c in CALLS]
            a,b=map(min,dates)
            assert a<b
            other=[(d,p) for name,(d,p) in all_acts.items() if not any(
                   name.startswith('CZ.01.01.01/05/'+c+'/') for c in CALLS)]
            counts=Counter('prior' if d<a else 'between' if d<b else 'later' for d,p in other)
            stats.update(counts)
            stats['any']+=bool(other)
            stats['ties']+=sum(d in (a,b) for d,p in other)
            stats['pre']+=any(d<b for d,p in other)
            stats['optak']+=sum(p.startswith('Operační program Technologie') for d,p in other)
            for phase in counts:
                stats[phase+'_ids']+=1
        profiles.append([group,len(ids),*[stats[k] for k in PORTFOLIO[2:]]])
    assert len(awards['25036441'])==5
    assert {q.split('/')[-1] for q in awards['25036441']}=={'0001718','0007061','0010707','0002889','0008923'}
    for n,key,amt,aid,end in [
        (1413,'25036441',1971000,985500,'2024-11-25'),
        (1444,'28742893',490000,367500,'2024-09-12'),
        (1664,'25576909',495000,371250,'2025-01-15'),
        (1830,'28742893',490000,367500,'2026-03-26'),
        (1880,'25576909',750000,562500,'2026-04-20'),
        (1965,'25036441',1995000,1496250,None)]:
        row=next(r for k,i,r in all_rows if i==n)
        assert str(row[14])==key and row[27]==amt and row[28]==aid
        assert (str(row[20])[:10] if row[20] else None)==end
        if n in [1444,1830]:
            assert not row[36] and row[31:33]==(amt,aid)
    return [[str(v) for v in row] for row in output],profiles


def check():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',action='store_true')
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    file=HERE/'counts.csv'
    with (HERE/'readings.csv').open() as source:
        readings=list(csv.DictReader(source))
    used=set()
    for path in HERE.glob('*.md'):
        used.update(re.findall(r'\[([A-Z][A-Z0-9]+)\b',path.read_text()))
    assert len(used)==len(readings)==49 and used=={r['id'] for r in readings}
    portfolio=HERE/'portfolio.csv'
    if args.raw or args.write:
        for record in readings:
            assert hashlib.sha256((CACHE/record['id']).read_bytes()).hexdigest()==record['sha256']
        actual,profiles=compute()
        if args.write:
            with file.open('w') as f:
                w=csv.writer(f,lineterminator='\n')
                w.writerow(FIELDS)
                w.writerows(actual)
            with portfolio.open('w') as f:
                writer=csv.writer(f,lineterminator='\n')
                writer.writerow(PORTFOLIO)
                writer.writerows(profiles)
    with portfolio.open() as f:
        names,*items=csv.reader(f)
    assert names==PORTFOLIO
    assert [r[:11] for r in items]==[
        ['both_calls','100','55','52','20','45','17','30','75','24','1'],
        ['one_per_call','82','44','42','17','37','12','25','62','13','0']]
    assert items[0][-1]=='118'
    if args.raw or args.write:
        assert [[str(x) for x in r] for r in profiles]==items
    assert D('1646.4')*114==D('187689.60')
    assert D('2725500')*D('1.21')==3297855
    assert 490000*2*3//4==735000 and 50000//5==10000
    with file.open() as f:
        header,*rows=csv.reader(f)
    assert header==FIELDS and len(rows)==6
    assert [bin_index(n) for n in (489999,490000,499999,500000,510000,740000,750000,750001,760000,760001)]==[0,1,1,2,3,4,5,6,6,7]
    assert 24*3+24+16==112 and 112*600==67200
    assert 30-(25+5)==0 and (30+20)-25==25
    if args.raw or args.write:
        assert actual==rows
    for row in rows:
        assert int(row[2])==sum(int(x) for x in row[3:11])
    assert [int(r[2]) for r in rows]==[360,359,359,402,185,181]
    assert [int(r[4]) for r in rows[:2]]==[173,166]
    assert [int(r[7])+int(r[8]) for r in rows[3:5]]==[108,41]
    assert all(int(r[9])==0 for r in rows[3:])
    assert D(rows[-1][-1])-D('39303286.82')==D('45614223.25')
    assert D(499999)*D('.75')-D(500000)*D('.50')==D('124999.25')
    print('Six distributions checked. The scenario fixes quantities and participation.')


if __name__=='__main__':
    check()
