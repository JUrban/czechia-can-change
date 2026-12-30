"""Recheck the village case, bilingual decision exercise and illustrative audit.
Run at the repository root. --raw uses pdftotext on the acquired PDF bytes.
"""
from pathlib import Path
import csv, hashlib, re, subprocess, sys

def page(key,n):
    raw=subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),'.cache/'+key,'-'])
    return ' '.join(raw.decode('utf8').split())

def validate(raw=False):
    with open('research/permit-decisions/readings.csv') as f:
        register=list(csv.DictReader(f))
    with open('evidence/sources.csv') as f:
        sources={s['id']:s for s in csv.DictReader(f)}
    keys={r['id'] for r in register}
    assert len(keys)==len(register)
    for r in register:
        k=r['id']
        assert [r['url'],r['accessed'],r['sha256']]==[sources[k][a] for a in ('url','retrieved','sha256')],k
        if raw:
            assert hashlib.sha256(Path('.cache/'+k).read_bytes()).hexdigest()==r['sha256']
    ask,estimate,award,later=22003850,44007700,16000000,32340800
    assert ask*2==estimate and round(100*award/later,2)==49.47
    if raw:
        vote=page('PVKD',1)
        assert all(w in vote for w in ['10.04.2025','88/2025/ZK-5','243 500 000','93/ZK/25'])
        assert '243 500 000' in page('PVKA',1)
        record=page('PVKA',6).split('Obec Přední Výtoň ČOV Přední Výtoň ')
        assert len(record)==2
        head,body=record[1].split(' 14 - ',1)
        fmt=lambda n:f'{n:,}'.replace(',',' ')
        assert head.startswith(fmt(ask)+' ') and head.endswith(' '+fmt(award))
        assert fmt(estimate) in body[:145]
        notice=page('PVINFO',1)
        assert fmt(later)+',00' in notice and fmt(award)+',00' in notice and '49,47%' in notice
        assert 'Usnesení č. 54/2025 bylo schváleno' in page('PVM635',3)
        assert '29. září 2026' in page('PVN658',35)
    old,new=[6*50*m//60+30 for m in (25,40)]
    assert (old*750,new*750,new-old)==(116250,172500,75)
    for lang in 'ce':
        paper=[Path('manuscript/00'+lang+'08p1'+s+'.md').read_text() for s in ['']+list('abcdefghijk')]
        assert all(t.splitlines()[0].endswith(f'· {i} / 12') for i,t in enumerate(paper,1))
        assert keys <= set(re.findall(r'\[([A-Z0-9]+)\]',' '.join(paper)))
        assert set(re.findall(r'^\|([A-E])\|',paper[9],re.M))==set('ABCDE')
        fmt=lambda n:f'{n:,}'.replace(',',' ' if lang=='c' else ',')
        assert all(fmt(n) in paper[1] for n in (ask,estimate,award,later))
        assert all(fmt(n) in paper[-1] for n in (new,new*750,new-old))
    print(len(keys),'permit records, grant stages, two exercises and audit costs checked.')

if __name__=='__main__':
    validate('--raw' in sys.argv)
