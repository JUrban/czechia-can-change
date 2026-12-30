"""Independent arithmetic and cache checks for the care paper."""
from decimal import Decimal as D
from pathlib import Path
import math, re, tempfile, subprocess

def validate(read,raw=False):
    data=lambda name:read('lt-'+name)
    for k,n in [('czech',176),('home-health',33),('singapore',18),('dutch',54)]:
        assert len(data(k))==n
        assert Path(f'evidence/lt-{k}.csv').read_bytes()==Path(f'research/longcare/{k}.csv').read_bytes()
    hc=data('home-health')
    for r in hc:
        assert D(r['patients'])==sum(D(r[k]) for k in ('age0_19','age20_64','age65_plus'))==D(r['men'])+D(r['women'])
    assert len({r['provider_area'] for r in hc[19:]})==14
    for key in list(hc[0])[3:]:assert D(hc[18][key])==sum(D(r[key]) for r in hc[19:])
    for r in data('dutch'):assert int(r['with_wlz'])+int(r['without_wlz'])==int(r['total'])
    v=[r for r in data('dutch') if r['date']=='2026-11-01' and r['sector']=='VenV']
    assert [sum(int(r[k]) for r in v) for k in ('with_wlz','without_wlz','total')]==[18140,866,19006]
    staff=data('staff')
    assert len(staff)==53 and len({r['service_id'] for r in staff})==42
    for r in staff:
        assert D(r['direct'])==sum(D(r[k]) for k in ('social_workers','social_service_staff','other'))
    assert sum(D(r['direct']) for r in staff)==D('572.22')
    assert sum(D(r['direct']) for r in staff if r['service_id']=='3110951')==16
    assert len(data('plan'))==18
    for r in data('plan'):
        y,a,b,c,d,e=map(int,[r['year']]+list(r.values())[3:])
        assert 2027<=y<=2032 and abs(e)<=1 and a==b+c+d+e
    for r in data('prague'):
        nums=list(map(int,list(r.values())[3:]))
        assert sum(nums[:10])==nums[10] and sum(nums[11:17])==nums[17] and nums[10]-nums[17]==nums[18]
    for r in data('cpos'):
        assert sum(map(int,list(r.values())[3:10]))==int(r['income'])==int(r['expenses'])
    for r in data('cpos-outlook'):
        y,fee,town,grant,other,tot,wage,rest=map(int,r.values())
        assert fee+town+grant+other==tot==wage+rest
    for k,n in [('fees',686),('visits',336),('reserve',72)]:assert n==len(data(k))
    for r in data('fees'):
        h,n,d,ex,total,rate=map(int,list(r.values())[:6])
        def invoice(m):
            return 0 if ex else round(D(m)*(165 if m<=80*60 else 145)/60,2)
        assert total==h*60+n*d
        assert D(r['exact_czk'])==invoice(total)
        assert D(r['change_czk'])==invoice(total)-invoice(h*60)
        rounded=h*60+math.ceil(d/5)*n*5
        if total<=4800<rounded:assert not r['rounded_sensitivity_czk']
        else:assert D(r['rounded_sensitivity_czk'])==invoice(rounded)
    for r in data('visits'):
        a,d,wd,we,miss=map(int,list(r.values())[1:])
        masks=[]
        for weekend in [False,True]:
            valid={'touskov':range(420,1140),'praha7':range(450,1170 if weekend else 1260),'trutnov':range(420,1200)}
            permitted=set(valid[r['site']])
            if weekend and r['site']=='trutnov':permitted-=set(range(900,960))
            masks.append(set(range(a,a+d))<=permitted)
        assert (wd,we)==(10*masks[0],4*masks[1]) and wd+we+miss==14
    for r in data('reserve'):
        used,travel,rate,staff,n,pay,car,admin,gross,fees,gap=map(D,r.values())
        assert n==28*used and car==n*40 and admin==19200+used*1200
        assert abs(pay-staff*rate*280*(travel+25)/60)<D('.005')
        assert gross==pay+car+admin and fees==used*1925 and gap==gross-fees
    if raw:
        with tempfile.TemporaryDirectory(dir='tmp') as tmp:
            subprocess.run(['python3','tools/longcare_first.py',tmp],check=True)
            for f in Path(tmp).glob('*.csv'):
                if f.name!='reviewed.csv':
                    assert f.read_bytes()==(Path('research/longcare')/f.name).read_bytes()
        def source(k):
            return ' '.join(Path('.cache/'+k+'.txt').read_text().split())
        for ident,term in [('LTA25290','místně příslušný úřad městské části'),('LTNZ290','informuje Magistrát'),
            ('LTHZ4','tj. 81 hodin a více'),('LTPC1','7:30–19:30'),('LTQF8','Opatření 6.c'),
            ('LTCO2','RR 0.89, 95% CI 0.81 to 0.97'),('LTPP3','započatých 5 minut'),
            ('LTCPD5','od 07:00 hodin do 19:00'),('LTQF2','385 048 254 131 73 159 57 757')]:
            assert term in source(ident),ident
        for r in data('prague'):
            rawtext=source(r['source'])
            for num in list(r.values())[3:-1]:
                token=f'{int(num)/1000:,.1f}'.replace(',',' ').replace('.',',')
                if num=='740000':token='Odpisy HIM a NHIM 740'
                if int(num)>0:assert token in rawtext,num
        for r in data('cpos'):
            digits=re.sub(r'[^0-9]','',source(r['source']))
            for num in list(r.values())[3:]:assert num in digits,num
        for r in data('cpos-outlook'):
            for num in list(r.values())[1:]:assert f'{int(num):,}'.replace(',',' ') in source('LTCPD2')
    print('Long-term care verified for 14 Czech regions, 53 service lines, 18 forecasts and 1,094 timetable, price and staffing scenarios.')
