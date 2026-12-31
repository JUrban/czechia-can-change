"""Recheck source identity, list membership and the two incompatible calendars."""
import csv
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import re
import sys

here = Path(__file__).resolve().parent
rows = list(csv.DictReader((here/'readings.csv').open()))
assert len({r['id'] for r in rows}) == len(rows)
assert all(len(r['sha256'])==64 for r in rows)
assert 18+12+9==39==40-1
assert round(18/44*100)==41
# JRTR §13 and JRRE §§8, 23. These are contrasting reconstructions, not
# party-specific service findings. Neither corresponding day is a public holiday.
ends=[]
for d in (8,19):
    end = date(2023,2,d)
    while end.weekday()>=5:
        end+=timedelta(days=1)
    ends.append(end)
assert ends==[date(2023,2,8),date(2023,2,20)]
assert ends[0]<date(2023,2,9)<ends[1]
assert max(ends)<date(2023,4,5)<date(2023,4,6)
assert date(2024,10,15)<date(2024,12,30)<date(2025,11,5)<date(2025,11,28)
assert date(2026,12,2)<date(2027,1,1)<date(2027,1,20)<date(2027,6,30)
assert 6*4*750==18000
# Synthetic exercise. The period is deliberately free of Czech public holidays.
served=date(2027,6,14)
days=[served+timedelta(days=n) for n in range(1,16)]
working=[d for d in days if d.weekday()<5]
assert working[9]==date(2027,6,28) and days[-1]==date(2027,6,29)
assert working[9].weekday()==0 and days[-1].weekday()==1
assert 5+8+7+7+8==35

if '--raw' in sys.argv:
    cache=Path('.cache')
    for r in rows:
        assert sha256((cache/r['id']).read_bytes()).hexdigest()==r['sha256'],r['id']
    def source(k):
        return ' '.join((cache/(k+'.txt')).read_text().replace('\u200b','').replace('\uf06a','').split())
    def contains(k,*phrases):
        s=source(k)
        for t in phrases:
            assert t in s,(k,t)
    lists=[re.findall(r'TN02\d{6}',source(k)) for k in ('JRTP','JRTL','JRTX')]
    assert [len(v) for v in lists]==[18,12,9] and len(set(sum(lists,[])))==39
    assert lists[1][3]=='TN02000056'
    contains('JRTL','nedostatku disponibilních prostředků')
    contains('JRTX','nebyly doporučeny k podpoře')
    contains('JRTA','44 návrhů','40 návrhů','Z 39 návrhů','18 návrhů','41%','6,1 mld. Kč','25 %','SME-08')
    contains('JRGA','[35] Obiter dictum','uzpůsobit poučení','plyne lhůta k podání žaloby')
    contains('JRTR','TN02000056','8. 12. 2022','5. 4. 2023')
    contains('JRRE','8. 12. 2022','5. 4. 2023','19. 12. 2022','6. 4. 2023')
    contains('RNJ','TN02000056','14 A 49/2023-16','TACR/119-9/2022','TACT/119-9/2022',
             'žádný další opravný prostředek','žalobu nelze odmítnout jako opožděnou')
    contains('JRLAWJ','Žalobu lze podat do dvou měsíců','Zmeškání lhůty pro podání žaloby nelze prominout')
    contains('JRDV','4. 3. 2025','10 pracovních dnů','60 dnů','dalších 30 dnů','opakování hodnoticího procesu')
    contains('JRDT','není přípustný žádný opravný prostředek')
    contains('JRDI','hlavního uchazeče')
    contains('JRSI195','18. 12. 2026','nestaví lhůty stanovené v části třetí')
    contains('JRSI191','2. 12. 2026','20. 1. 2027','30. 6. 2027')
    contains('JRSZ','SME-08 Stížnosti ve veřejné soutěži v7','8.7 Podávání stížností','130/2002 Sb.')
    contains('JRBH','návrh zákona 30. 12. 2024')
    rule='Lhůta pro podání žaloby podle soudního řádu správního počíná běžet ode dne doručení sdělení o námitkách.'
    contains('JRB1','K § 72 Námitky','10 As 216/2015-34','K § 73 Vyřízení námitek',rule)
    contains('RSA','§ 74 Vyřízení námitek','do 15 dnů ode dne doručení','§ 95','1. ledna 2027',
             'Předsednictvo je nadřízeným správním orgánem Technologické agentury',rule)
    print('Original documents, 39 proposals and contradictory date passages checked.')
print('Conflicting calendars, list totals, legislative chronology, costs and both training deadlines checked.')

assert (date(2014,5,15)-date(2014,4,4)).days==41
assert date(2018,11,20)<date(2019,6,26)
assert 2*750000==1500000
if '--raw' in sys.argv:
    contains('RNOB','within six weeks of the date of the decision','You may bring an interpreter',
             'will be conducted in Dutch','no more than 45 minutes')
    contains('JRNB','ECLI:NL:RVS:2024:2812','25 januari 2022','8 november 2022',
             'other parties, to be hired for the execution of the research','ECLI:NL:RVS:2019:1984',
             'Het hoger beroep is ongegrond')
    contains('JRNF','26 juni 2019','20 november 2018','750.000,00','70% uit personeelskosten',
             'tijdelijk dienstverband','Het hoger beroep is gegrond')
    contains('JRNE','22 januari 2020','drie keer een A+','plaats 20','plaats 35','de 34 hoogst',
             'het cv van referent 3','pagina 12 tot en met pagina 18','Het hoger beroep is ongegrond')
    contains('JRSP','14 March 2011','15 July 2013','28 March 2014','4 April 2014','15 May 2014',
             'satisfactorily accounted for the delay','nevertheless dismiss their appeal',
             '$22,000','$15,000','reduced by a third')
    contains('JRSME','1993','September 2005','has not accounted for the delay','a reasonable argument')
    contains('JRSG','within 3 months after the date of the omission','2 working days after it is filed',
             'Unless the summons is filed within 14 days after such permission was granted')
    print('Dutch standing and assessment, Singapore letters, time and costs checked.')
