"""Check the mechanism, conditional examples and the two Dutch court series."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

here=Path(__file__).resolve().parent
cache=here.parents[1]/'.cache'

def table(name):
    with (here/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

readings=table('readings.csv')
searches=table('dockets.csv')
assert len(readings)==30 and len(searches)==5
items=readings+searches
assert len({r['id'] for r in items})==len(items)
assert len({r['url'] for r in items})==len(items)
notes='\n'.join(f.read_text() for f in here.glob('*.md'))
for r in items:
    assert r['url'].startswith('https://') and re.fullmatch('[a-f0-9]{64}',r['sha256'])
    if r in readings:
        assert re.search(r'\b'+r['id']+r'\b',notes),r['id']
for series,count in [('HR',2148),('PHR',1188)]:
    group=[r for r in searches if r['series']==series]
    assert [int(r['offset']) for r in group]==list(range(0,count,1000))
    assert sum(int(r['results']) for r in group)==count
    assert [r['matches'] for r in group if r['matches']]==([] if series=='HR' else ['ECLI:NL:PHR:2026:1096'])

# The annex, point 3, uses 20%, 20%, 60%. Work in tenths of a point.
# Only the appraisal ground in §37(1)(d) is represented. No automatic decision.
def ministry_section_director(quality,pace,management):
    assert all(x in range(5) for x in (quality,pace,management))
    score=2*quality+2*pace+6*management
    band=sum(score>=boundary for boundary in (5,15,25,35))
    return score,band,band in (0,1),management in (0,1)

assert ministry_section_director(3,3,2)==(24,2,False,False)
assert ministry_section_director(3,3,1)==(18,2,False,True)
assert ministry_section_director(0,0,2)==(12,1,True,False)
assert ministry_section_director(4,4,0)==(16,2,False,True)
assert ministry_section_director(4,4,4)==(40,4,False,False)
assert 8+12+15+10+15==60
participants,mentors=8,4
base=participants*48+mentors*12+4*8+96
practice=2*(participants+mentors)+mentors
review=2*4+2*(participants+mentors)*20/60+2*4
assert (base,practice,review)==(560,28,24)
assert [n*750 for n in (base,review,base+review,base+review+practice)]==[420000,18000,438000,459000]
print('Checked separate appraisal grounds, practice time, two budgets and the Dutch docket search record.')

if '--raw' in sys.argv:
    for r in items:
        assert sha256((cache/r['id']).read_bytes()).hexdigest()==r['sha256'],r['id']
    seen={'HR':set(),'PHR':set()}
    for r in searches:
        records=ET.parse(cache/r['id']).findall('./{*}entry')
        ids={e.findtext('{*}id') for e in records}
        assert len(records)==len(ids)==int(r['results'])
        assert not ids.intersection(seen[r['series']])
        assert all(i.startswith('ECLI:NL:'+r['series']+':') for i in ids)
        seen[r['series']].update(ids)
        matches=[e.findtext('{*}id') for e in records if '26/00220' in e.findtext('{*}title','')]
        assert ' '.join(matches)==r['matches']
    def contains(key,*terms):
        doc=' '.join((cache/(key+'.txt')).read_text().split())
        for term in terms:
            assert term in doc,(key,term)
    contains('WV195','dnem 1. listopadu 2026','hrozí-li nebezpečí z prodlení',
             'jeho manažerská činnost','s občasnými výhradami','do 15 dnů ode dne',
             '2 po sobě jdoucích pracovních hodnocení','podle § 72 odst. 7 se postupuje')
    contains('WV36','V = 0,2 x A + 0,2 x B + 0,6 x C','alespoň 1,5 bodu a méně než 2,5 bodu')
    contains('WVZP','nejvýše však dvakrát','pouze příslušná osoba','po dobu 5 let')
    contains('WVOSR','objektivně odůvodněno legitimním cílem','přiměřený a nezbytný prostředek')
    contains('KICZLAB','2 měsíců ode dne, kdy měl pracovní poměr skončit')
    contains('WVD02025','18. 12. 2023','20. 12. 2023','21. 12. 2023','nelze pokládat za odvetné opatření',
             '22. října 2025','věc mu vrátil k dalšímu řízení')
    contains('WVD12024','16. 10. 2023','21. 11. 2023','22. 11. 2023','oproti návrhu nebyly žádné změny')
    contains('WVD22025','soukromoprávní','21. srpna 2025')
    contains('WHC1','3.2.26.','3.6.5.','20 februari 2025')
    contains('WHC2','6.6.2.','5 januari 2024','15 februari 2024','29 maart 2024','23 oktober 2025')
    contains('WHRPT','meer informatie beschikt','als getuige gehoord','e-mailwisseling van eind november 2022',
             'geen causale relatie','incorrecte afhandeling')
    contains('WHCP','26/00220','GHSHE:2025:2920','29 juli 2026','door de rolraadsheer zijn geweigerd',
             '13 november 2026','tot verwerping van zowel het principale als het incidentele cassatieberoep')
    contains('WKC573','In 2016, ILOD','experienced middle managers','six to twelve years')
    contains('WPS583','one-off dialogue','executive coaching')
    contains('WPS584','second edition of 360-degree feedback')
    contains('WPS586','over a hundred colleagues')
    contains('WPS250','annual quizzes','Between 2020 and 2022','at the earliest opportunity','83 cases','13 (16 per cent)')
    contains('WVSE','justice cannot be fully done')
    contains('WCS6','20 June 2013','S$1,000','12 February 2014')
    print('Matched 30 documents, five dated search results, cases, statutory passages and programme accounts.')
