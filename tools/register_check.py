"""Check whether December changes to column AA extend outside the broadband call.
Keep only aggregate counts for the rest of the register.
"""
from broadband import prefix, D, re, etree, zipfile, Path
from digital import save
from collections import defaultdict

def snapshot(key):
    with zipfile.ZipFile(Path('.cache')/key) as z:
        strings=[s.findtext('{*}t') for s in etree.fromstring(z.read('xl/sharedStrings.xml'))]
        rows=z.read('xl/worksheets/sheet1.xml').split(b'<row ')[6:]
    amounts=defaultdict(set)
    for r in rows:
        number=re.search(rb'<c r="H\d+" [^>]*t="s"><v>(\d+)</v>',r)
        if not number: continue
        key=strings[int(number[1])]
        if not key: continue
        fields=re.findall(rb'<c r="A[ABC]\d+" [^>]*><v>([^<>]+)</v>',r)
        if len(fields)!=3:
            amounts[key].add(None)
            continue
        amounts[key].add(tuple(D(s.decode()).quantize(D('0.01')) for s in fields))
    return {k:next(iter(v)) for k,v in amounts.items() if None not in v and len(v)==1}

def compare():
    old=snapshot('DGNOV')
    new=snapshot('DGDEC')
    common=old.keys() & new.keys()
    print('Usable November, December, matched',len(old),len(new),len(common))
    for group in ('call','other_01','other_programmes'):
        ids=[i for i in common if ('call' if i.startswith(prefix) else 'other_01' if i.startswith('CZ.01.') else 'other_programmes')==group]
        same=[i for i in ids if old[i][1:]==new[i][1:]]
        yield [group,len(ids),len(same),sum(old[i][0]==old[i][1] for i in same),
               sum(new[i][0]==new[i][1] for i in same),sum(new[i][0]>old[i][0] for i in same),
               sum(new[i][0]<old[i][0] for i in same)]

if __name__=='__main__':
    save('register-break','group matched stable_ab_ac aa_equals_ab_nov aa_equals_ab_dec aa_up aa_down',list(compare()))
