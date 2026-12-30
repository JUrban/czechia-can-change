"""OP TAK Energy Savings II. Keep dates and claims, including blanks. No company names."""
from collections import defaultdict, Counter
from decimal import Decimal as D
from broadband import keys,subset,labels
from power import save

prefix='CZ.01.04.01/01/24_049/'
call_end='2026-10-31'
def records(key):
    grouped=defaultdict(list)
    for n,item in subset(key,prefix):
        grouped[item[0]].append((n,item))
    for k,g in sorted(grouped.items()):
        assert len(set(it for n,it in g))==1,k
        indices=[n for n,it in g]
        assert indices==list(range(min(indices),max(indices)+1))
        item=g[0][1]
        if item[9]:
            assert D(item[9])==sum(map(D,item[10:13])),k
        else:assert not any(item[9:13]),(key,item[8:13])
        yield [keys[key],min(indices),max(indices),len(g),item[0],*item[2:]]

def process():
    entries=[]
    for key in keys:
        batch=list(records(key))
        entries.extend(batch)
        print(key,len(batch),sum(x[3] for x in batch),sum(bool(x[9]) for x in batch),sum(x[8]>call_end for x in batch),sum(D(x[13]) for x in batch if x[13]))
    head='snapshot first_row last_row rows project '+' '.join(labels[2:])
    save('power-grants',head,entries)
    seen=defaultdict(list)
    for e in entries:seen[e[4]].append(e)
    check=[]
    for pid,g in seen.items():
        current=g[-1]
        old=g[0]
        if current[0]!=max(keys.values()):continue
        check.append([pid,current[10],old[0],old[8],current[8],current[9],current[5],current[13],current[17]]+['']*9)
    save('kontrola-uspor','projekt kraje_NUTS3 prvni_seznam prvni_plan posledni_plan konec_v_seznamu stav EU_akt_Kc EU_zadosti_Kc rozhodnuti_verze schvaleny_konec doklad_dokonceni srovnavaci_investice zdroj_kapacity termin_posudku 323000_hodnota_jednotka 327005_hodnota_jednotka dalsi_krok',sorted(check))
if __name__=='__main__':process()
