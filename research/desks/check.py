"""Fictional calendars, price examples, bill genealogy and source integrity."""
import csv, sys, re, hashlib, subprocess
from datetime import datetime, date, timedelta
from pathlib import Path
from statistics import mean

folder=Path(__file__).parent
with (folder/'readings.csv').open() as f:
    rows=list(csv.DictReader(f))
records={r['id']:r for r in rows}
assert len(rows)==len(records)==len({r['sha256'] for r in rows})

def verify():
    friday=datetime(2027,1,29,10)
    monday=datetime(2027,2,1,8)
    assert (friday.weekday(),monday.weekday())==(4,0)
    assert monday-friday==timedelta(hours=70)
    jan,feb=map(lambda d:d.month,(friday,monday))
    assert (jan,feb)==(1,2)
    for oct_income,jan_income in [(21000,12000),(12000,21000)]:
        incomes=[oct_income,18000,18000,jan_income]
        first,second=mean(incomes[:3]),mean(incomes[1:])
        assert sorted((first,second))==[16000,19000]
        assert (second-first)*3==jan_income-oct_income
    assert (6*2,6*3)==(12,18)
    assert 18000-15500==2500
    inserted=date(2027,1,11)
    logged_in=date(2027,1,18)
    assert 0<logged_in.toordinal()-inserted.toordinal()<10
    dates=[d+timedelta(days=30) for d in (inserted,logged_in)]
    assert dates==[date(2027,2,10),date(2027,2,17)] and all(d.weekday()==2 for d in dates)
    g=[*range(1,11),12,*range(14,21),*range(26,31),*range(32,38),39]
    assert len(set(g))==30 and {33,34,37}<=set(g)
    assert sorted(set(range(1,40))-set(g))==[11,13,21,22,23,24,25,31,38]
    assert 183+3+0==186
    def age_2026(dob,month,day):
        return 2026-dob.year-int((month,day)<(dob.month,dob.day))
    births=[date(2014,3,d) for d in (1,2)]
    assert [age_2026(d,3,1) for d in births]==[12,11]
    assert [age_2026(d,3,10) for d in births]==[12,12] and 850-300==550
    assert 10000*60//50==9000*60//45==12000
    assert [13*(45-minutes) for minutes in (0,20,45)]==[585,325,0]
    assert 78+25==103 and 36+4==40
    assert (4*45//60+2+1)*600==3600
    assert date(2022,11,15)-date(2022,11,2)==timedelta(days=13)
    assert datetime(2022,12,21,0,23)-datetime(2022,12,21)==timedelta(minutes=23)
    docs='\n'.join(p.read_text() for p in folder.glob('*.md'))
    for dest in re.findall(r'\]\(([^()]+)\)',docs):
        if not dest.startswith(('http','#')):
            assert (folder/dest.split('#')[0]).is_file(),dest
    assert {k for k in records if re.search(r'\b'+k+r'\b',docs)}==set(records)
    print('Liberec, Brno and both fictional appeal calendars checked. 30 points in the second G group.')

def raw():
    def norm(text):return ' '.join(text.split())
    def txt(key):
        if key=='LIB142':
            return norm(subprocess.check_output(['pandoc','-f','docx','-t','plain','--wrap=none','.cache/'+key],text=True))
        return norm(Path('.cache/'+key+'.txt').read_text())
    for k,r in records.items():
        assert hashlib.sha256(Path('.cache/'+k).read_bytes()).hexdigest()==r['sha256'],k
    assert '6129Marian Jurečka27385-42587.docx' in txt('LIB87')
    assert 'rozhodnutí o zvýšení nebo snížení výše dávky počíná běžet vložením' in txt('LIB102')
    for k in ('LIB142','LIB131','LIB133','PWSA','TXCZLAW'):
        t=txt(k)
        assert 'pouze s úředně ověřeným podpisem tohoto člena domácnosti' in t,k
        assert 'Je-li vyloučeno doručování prostřednictvím informačního systému dávky podle § 85 odst. 1' in t,k
    assert 'na podatelnu nebo do sběrného boxu' in txt('LIB142')
    grouping='G1 až G10, G12, G14 až G20, G26 až G30, G32 až G37 a G39'
    assert all(str(n)+') '+grouping in txt('LIB132') for n in (33,34))
    assert 'přihlášených 186 přítomných, pro 183, proti nikdo' in txt('LIB152')
    assert 'A Ano: 183 N Ne: 0' in txt('LIB155')
    assert 'ověřen' not in txt('LIB101') and 'Podpis:' in txt('LIB101')
    assert 'podpisy na souhlasu nemusejí být úředně ověřené' in txt('LIB66')
    assert '5c8ab8e7-509f-693e-f812-b65066637402' in records['LIB101']['url']
    assert all('5c8ab8e7-509f-693e-f812-b65066637402' in Path('.cache/'+k+'.links').read_text() for k in ['LIB81','LIB82'])
    answer=txt('LIB61').split('Jak se odvolat proti rozhodnutí o dávce státní sociální pomoci?')[1].split('Přehodnocování dávky')[0]
    assert '30 dnů ode dne jeho doručení' in answer and 'v doručeném dopise' in answer
    assert 'vložení' not in answer and 'vyloučili' not in answer
    assert 'Kdybyste čekali až na výplatu dávky' in txt('LIB66')
    assert 'vložením uvedeného rozhodnutí do spisu' in txt('TXCZLAW')
    assert 'výše dávky klesla na 0 Kč' in txt('TXCZLAW')
    assert 'Nárok na dávku vzniká nejdříve za měsíc' in txt('PWLAB')
    assert 'nemají nárok na náhradu nákladů' in txt('REL119')
    assert 'na náklady účastníka' in txt('CZPROCED')
    assert 'o dávce státní sociální pomoci' in txt('LIB68')
    assert 'na okopírování dokumentů' in txt('LIB43') and 'přes osm tisíc' in txt('LIB43')
    assert 'do 15 dnů od doručení rozhodnutí' in txt('LIB67')
    assert 'Pátek nejsou úřední hodiny' in txt('LIB111')
    assert 'každý pátek od 9.00 do 11.00' in txt('LIB108')
    assert '2025 prošlo 75 seniorů' in txt('LIB143')
    assert '760 osob ze 159 knihoven' in txt('LIB144')
    assert '25. března 2025' in txt('LIB146') and 'na dobu neurčitou' in txt('LIB41')
    assert re.findall('černobílá A4 (\\d+) Kč',txt('LIB135'))==['2','3']
    assert 'Jeugdtegoed' in txt('LIB48') and '103 IDO-bezoekers' in txt('LIB48')
    assert 'mag je niet meekijken' in txt('DGPRIV')
    assert 'automatisch Jeugdtegoed' in txt('LIB90')
    assert 'voor 12 maart 2026 geen brief' in txt('LIB91')
    assert '10 maart tot en met 30 november' in txt('LIB91')
    assert 'op 1 maart 2026 twaalf jaar' in txt('LIB106')
    assert '€ 850,- per jongere' in txt('LIB106') and '€ 300,- per kind' in txt('LIB106')
    assert '5:30pm' in txt('LIB29').split('ServiceSG Centre Woodlands')[-1][:250]
    assert 'Apply for financial assistance' in txt('LIB51')
    assert 'HDB to CPF' in txt('LIB28') and '26 Community Kakis' in txt('DGSGA')
    assert 'population density and demographics' in txt('LIB27')
    assert all(v in txt('LIB95') for v in ('13%','50 minutes','45 minutes','10,000','9,000','$1.5 million'))
    assert 'not submitting supporting documents' in txt('LIB96')
    assert 'four to six weeks once the necessary documents' in txt('LIB97')
    from xml.etree import ElementTree as ET
    titles=[v.text for v in ET.parse('.cache/LIB184').findall('.//{*}entry/{*}title')]
    assert len(titles)==1000
    assert {v.split(',')[0] for v in titles if v.endswith(', 23/182')}=={'ECLI:NL:CBB:2024:32','ECLI:NL:CBB:2024:920'}
    assert '23 minuten' in txt('LIB158')
    assert all(a in txt('LIB159') for a in ('2 november 2022','15 november 2022','professionele rechtshulpverlener'))
    assert all(a in txt('LIB187') for a in ('ECLI:NL:CBB:2024:32','drie gevallen'))
    assert 'Geylang Serai' in txt('LIB163') and 'not submitting supporting documents' in txt('LIB162')
    assert '15 July 2026 to 20 June 2027' in txt('USGST')
    print('Checked',len(records),'source hashes, voting documents, forms, leaflets and operating details.')

if __name__=='__main__':
    verify()
    if '--raw' in sys.argv:raw()
