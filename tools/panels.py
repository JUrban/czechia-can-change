"""Reconcile two OP JAK review stages with the final table and four ERC CZ rounds."""
from pathlib import Path
from collections import Counter
import re
from decimal import Decimal as D
from power import save

def pages(k):
    return Path('.cache',k+'.txt').read_text().split('\f')
def ids(s):return re.findall(r'22_008/\s*(\d{7})',s)
def money(s):return D(s.replace(' ','').replace(',','.'))
def opjak():
    first={}
    for k in ('RO1','RO1R'):
        for i,p in enumerate(pages(k),1):
            if not ids(p):continue
            pid,=ids(p)
            score,=re.findall(r'Final score +(\d+)',p)
            if k=='RO1':first[pid]=(i,int(score))
            else:first[pid]+= (int(score),)
    second={}
    # 298 and 299 are identical. Use the corrected June 29 return (326).
    for n in sorted(set(range(298,324))-{299,309}|{325,326}):
        k='RH'+str(n)
        for i,p in enumerate(pages(k),1):
            if not ids(p):continue
            pid,=ids(p)
            a,=re.findall(r'Počet bodů ve? 1. kroku věcného hodnocení +(\d+)',p)
            b,=re.findall(r'Počet bodů ve? 2. kroku věcného hodnocení +(\d+)',p)
            c,=re.findall(r'Výsledný celkový počet bodů +(\d+)',p)
            v,=re.findall(r'Výsledek jednání o žádosti o podporu +(Nedoporučena|Doporučena)',p)
            assert pid not in second and int(a)+int(b)==int(c)
            second[pid]=(k,i,int(a),int(b),int(c),int(v=='Doporučena'))
    assert set(second)==set(ids(pages('RO2')[0]))|{'0004606'}
    early=set(ids(''.join(pages('ROLL'))))
    out=[]
    asked=approved=0
    group=None
    for i,p in enumerate(pages('ROF'),1):
        for line in p.splitlines():
            if line.startswith('A)'):group='field'
            if line.startswith('B)'):group='general'
            if 'ŽÁDOSTI ZAŘAZENÉ DO ZÁSOBNÍKU' in line:group='reserve'
            if 'NEÚSPĚŠNÉ ŽÁDOSTI' in line:group='unsuccessful'
            if not ids(line) or line.startswith('*'):continue
            pid,=ids(line)
            rank=line.split('CZ.02.01.01/')[0].replace(' ','').replace('.','')
            amounts=re.findall(r'\b\d{1,3}(?: \d{3})+,\d{2}',line)
            x,roll,*other=map(money,amounts)
            asked+=x
            assert roll==asked,(pid,roll,asked)
            if other:
                y,total=other
                approved+=y
                assert total==approved,(pid,total,approved)
            else:y=''
            tail=line.split(amounts[-1])[-1].strip()
            m=re.search(r'^(\d+|-)\s+([1-6])\.',tail)
            assert m,(pid,tail)
            score,field=m.groups()
            orig=first.get(pid,('',''))
            phase=second.get(pid,('','','','','',''))
            out.append([pid,i,group,rank,field,int(pid in early),x,y,*orig[:2],orig[2] if len(orig)==3 else '',*phase,int(score) if score!='-' else ''])
    save('science-opjak','id_suffix final_page decision printed_rank ford august_list requested_czk approved_eligible_czk first_page first_score july_revision second_source second_page first_carried second_score combined recommended final_points',out)
    print(len(out),len(first),len(second),len(early),asked,approved)
    assert (len(out),len(first),len(second),len(early))==(76,66,57,15)
    assert {r[0] for r in out if r[5] and r[2] not in ('field','general')}==set()
    assert {r[0] for r in out if r[13] and r[13]!=(r[10] or r[9])}=={'0004606'}
    assert {r[0] for r in out if r[-1]!=(r[15] or r[10] or r[9])}=={'0004607','0004575','0004605','0004601','0004548'}
    assert all(bool(r[16])==(r[2]!='unsuccessful') for r in out if r[13])
    for group in ('field','general','reserve','unsuccessful'):
        rows=[r for r in out if r[2]==group]
        print(group,len(rows),sum(r[6] for r in rows),sum(r[7] or 0 for r in rows),sum(r[5] for r in rows))
    for ix in [13,14,15]:
        print('4582',ix,Counter('above' if r[ix]>out[50][ix] else 'equal' if r[ix]==out[50][ix] else 'below' for r in out if r[ix]))
def erccz():
    out=[]
    for n in (7,8,9,10):
        key='RX'+str(n)
        batch=[]
        for i,p in enumerate(pages(key),1):
            for line in p.splitlines():
                m=re.match(r'^\s*([\d. -]*?)\s*(LL\d{4})\b',line)
                if not m:continue
                rank,pid=m.groups()
                rank=rank.replace(' ','').replace('.','')
                if not rank:batch.append([key,i,pid,'excluded','','','','']);continue
                cols=re.split(r'  +',line.strip())
                amt=money(cols[-1])
                cost=money(cols[-2]) if n<10 else ''
                pts=money(cols[-3]) if n<9 else ''
                batch.append([key,i,pid,'selected' if amt else 'ranked only',rank,pts,cost,amt])
        print(n,len(batch),Counter(r[3] for r in batch),sum(r[-1] or 0 for r in batch),[(r[2],r[6],r[7]) for r in batch if r[6] and r[7] and r[6]!=r[7]])
        out+=batch
    save('science-erc-cz','source page proposal outcome rank points recognised_czk support_czk',out)
if __name__=='__main__':
    erccz()
    opjak()
