"""Audit Czech Chamber print 324. Input files are keyed by evidence/sources.csv."""
import csv, re
from datetime import datetime
from pathlib import Path
from lxml import html
from openpyxl import load_workbook

def write(name, columns, rows):
    with open('evidence/'+name+'.csv','w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(columns.split())
        writer.writerows(rows)

def clean(text):
    return ' '.join(text.split())

root=html.fromstring(Path('.cache/CZPS27').read_bytes().decode('cp1250'))
tables=root.xpath('//table')
assert len(tables)==1
filed={}
for i,row in enumerate(tables[0].xpath('.//tr')):
    cells=[clean(c.text_content()) for c in row.xpath('./td|./th')]
    if i==0:
        assert cells==['Číslo','Předkladatel','Dokument','Popis','Datum']
        continue
    number,_,document,desc,stamp=cells
    assert number not in filed
    filed[number]=(datetime.strptime(stamp,'%d. %m. %Y v %H:%M:%S').isoformat(),
                   int(bool(desc)),document.split()[0])
assert len(filed)==157
write('budget-filings','filing displayed_local_time has_description file',
      ((k,*v) for k,v in filed.items()))
print('Filings, entries on Nov 24 or 25, blank description fields',len(filed),
      sum(v[0][:10] in ('2026-11-24','2026-11-25') for v in filed.values()),
      sum(1-v[1] for v in filed.values()))

# Manual agreement by item, receiving chapter, giving chapters and amounts.
# First proposal is in part 2A (committee). All others are in 2B.
links=[
    ('2A',1,5,'','Water management'),
    ('2B',4,22,'2487','Sport'),
    ('2B',11,23,'2493','Performing arts'),
    ('2B',65,38,'2543','Technology Agency grants'),
    ('2B',120,52,'2457','EU funds and research'),
    ('2B',121,52,'2407','Regional development'),
    ('2B',131,56,'2484','Water rescue'),
    ('2B',133,56,'2485','Concessionary fares'),
    ('2B',134,57,'2486','Personal data protection'),
    ('2B',135,57,'2540','Regional schooling'),
]
packet=Path('.cache/CZPACKD.txt').read_text().split('\f')
wb=load_workbook(open('.cache/CZ371X','rb'),read_only=True,data_only=True)
sheet=list(wb['z 3. cteni'].values)
records=[]
for n in range(11,37):
    r=sheet[n-1]
    if r[0]:
        item=int(r[0])
        part,seq,page,key,subject=links[item-1]
        assert not key or key in filed
        assert re.search(r'^\s*'+str(seq)+r'\s+'+str(r[2])+r'\s+.*'+key,
                         packet[page-1], re.MULTILINE),item
    mode={'příjmy':'revenue','výdaje':'expenditure'}[r[4].split()[1]]
    assert not r[6] and not r[9] and ((r[7]>0) != (r[10]>0))
    amount=r[7]-r[10]
    assert (amount>0) == r[4].startswith('zvýšit')
    records.append((item,n,part,seq,page,key,subject,mode,int(r[2]),amount))
assert sum(max(0,r[-1]) for r in records)==sheet[36][7]==4281519657
assert sum(min(0,r[-1]) for r in records)==-sheet[36][10]
for item in range(1,11):
    for mode in ('revenue','expenditure'):
        assert sum(r[-1] for r in records if r[0]==item and r[-3]==mode)==0
write('budget-amendments','approved_item xlsx_row packet_part packet_item pdf_page filing purpose account chapter change_czk',records)
print('Positive expenditure lines',sum(max(0,r[-1]) for r in records if r[-3]=='expenditure'))
