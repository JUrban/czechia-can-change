"""Initial housing supply checks on the two independent area tests. Synthetic cases only."""
from decimal import Decimal as D
from fractions import Fraction as F
import hashlib, csv, json, re
from collections import Counter
from pathlib import Path

def source_table(path):
    keys='CZLEG PW215 HLAW HMMRT HMMRH HMMRD HARC HADM HMMRS HMMRL HMMRP SGCORE26 NLREGH HNLREG HNLEXT HNLREP1 HNLHT HNLHM'.split()
    with (path/'first-inputs.csv').open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['id','url','retrieved','sha256'])
        for key in keys:
            meta=json.loads(Path('.cache',key+'.meta').read_text())
            assert hashlib.sha256(Path('.cache',key).read_bytes()).hexdigest()==meta['sha256']
            writer.writerow([key,meta['final'],meta['date'],meta['sha256']])
    for key,parts in {'PW215':['od 10 000 m2','r) stavby pro hromadné bydlení','dnem 1. ledna 2028. Návrhy systemizací'],
                      'HMMRH':['i 9 999,99 m²','Přesně 50 % nestačí','podle § 12 správního řádu'],
                      'HMMRD':['do 30. června 2027','31. prosinci 2029']}.items():
        body=' '.join(Path('.cache',key+'.txt').read_text().split())
        for part in parts: assert part in body,(key,part)

def scenarios(path):
    # Decimal inputs in m². H, N, S denote exclusive residential, other exclusive, shared space.
    cases=[
        ('below','5700','3299.99','1000','600',False),
        ('threshold','5700','3300','1000','600',True),
        ('equal','4500','4500','1000','500',False),
        ('just_above','4500','4500','1000','500.01',True),
        ('proportional','4000','5000','2000','',False),
        ('shared_actual','4000','5000','2000','1600',True),
        ('larger_nonresidential','10100','12100','2000','1000',False),
        ('phase_a','3700','1800','700','300',False),
        ('phase_b','2500','1000','500','300',False),
        ('related_total','6200','2800','1200','600',True),
        ('unclear','4100','4900','2000','?',None)]
    with (path/'housing-examples.csv').open('w') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(['case','housing_exclusive_m2','other_exclusive_m2','shared_m2','shared_to_housing_m2','total_m2','residential_percent_display','test'])
        for case,h,n,s,a,expected in cases:
            home,other,shared=map(D,(h,n,s))
            total=home+other+shared
            if a=='?':
                assert expected is None and home*2<=total<(home+shared)*2
                w.writerow([case,h,n,s,a,total,'','verify'])
                continue
            if a:
                assert 0<=D(a)<=shared
                ratio=F(home+D(a))/F(total)
            else:
                # Official fallback for genuinely shared space if no better allocation is available.
                ratio=F(home)/F(home+other)
            result=total>=10000 and 2*ratio>1
            assert result==expected
            w.writerow([case,h,n,s,a,total,format(100*D(ratio.numerator)/D(ratio.denominator),'.5f'),'yes' if result else 'no'])
    for k in range(1,5):assert D(cases[7][k])+D(cases[8][k])==D(cases[9][k])
    print('Checked 11 synthetic floor schedules, including the combined project and unassigned use.')

def dutch(path):
    # Regional register pp. 6–8 vs nine independently printed municipal tables.
    # Re-extract only totals, dates and municipal names. Omit natural persons and contractors.
    import subprocess
    def load(name):
        return subprocess.check_output(['pdftotext','-layout','.cache/'+name,'-'],text=True).split('\f')
    pages=load('HNLHM')
    totals={}
    for n in [10,17,24,30,36,42,48,55,61]:
        t=' '.join(pages[n-1].split())
        name=t.split(' actieagenda')[0]
        assert 'projecten vergund maar nog niet gestart' in t.lower()
        if '<geen>' in t:
            units=0
        else:
            body=t.rsplit('Eindtotaal ',1)[1].split('*alle')[0].strip().removesuffix(' '+str(n))
            counts=[int(x.replace('.','')) for x in body.split()]
            units=counts[-1]
            assert sum(counts[:-1])==units,(name,counts)
        totals[name]=(n,units)
    region=load('HNLHT')
    seen=Counter()
    homes=Counter()
    social=Counter()
    first=Counter()
    for pg in region[5:8]:
        assert 'Projecten vergund maar nog geen start bouw' in pg
        for line in pg.splitlines():
            if not re.search(r'20[2-4]\d\s+20[2-4]\d',line):
                continue
            t=' '.join(line.split())
            # Two municipal labels wrap across the page number in the text layer.
            if t.startswith('7 Haag Raamweg 4 '):t='Den '+t[2:]
            if t.startswith('8 DH-11 Woudselaan '):t='Midden-Delfland '+t[2:]
            name=next(k for k in totals if t.startswith(k+' '))
            start,end,x,y,z=t.split()[-5:]
            assert x==y and 2025<=int(start)<=int(end)<=2045
            v=int(x.replace('.',''))
            seen[name]+=1
            homes[name]+=v
            first[int(start)]+=v
            if z!='-': social[name]+=int(z)
    assert sum(seen.values())==86
    assert sum(homes.values())==7486 and sum(social.values())==897
    assert 'Eindtotaal 15 45 270 849 6.098 209 7.486 897' in ' '.join(region[7].split())
    with (path/'haaglanden.csv').open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['municipality','page_local','local_units','regional_rows','regional_units','housing_association_social_units_listed'])
        for name,(n,units) in totals.items():
            assert homes[name]==units,(name,homes[name],units)
            writer.writerow([name,n,units,seen[name],homes[name],social[name]])
    print('Regional report matches municipal annex. Earliest reported delivery year, counting all units in each listed row',sorted(first.items()))

if __name__=='__main__':
    dest=Path('research/homes')
    source_table(dest)
    scenarios(dest)
    dutch(dest)
