"""Initial comparisons only. Use the hashed school sources in the acquisition cache."""
from pathlib import Path
import csv, hashlib, subprocess
import fitz
from collections import Counter
from openpyxl import load_workbook

root=Path('research/schools')
cache=Path('.cache')

def save(name,columns,lines):
    with (root/name).open('w',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(lines)

def pisa():
    text=subprocess.check_output(['pdftotext','-layout',cache/'EDP25','-'],text=True).split('\f')
    def fields(country,page):
        rows=[s.split()[1:] for s in text[page-1].splitlines() if s.strip().startswith(country+' ')]
        assert len(rows)==1
        return rows[0]
    assert 'Netherlands submitted' in text[18] and '±9.9%' in text[18]
    # OECD marks significant score differences in bold. pdftotext discards font data.
    pdf=fitz.open(cache/'EDP25')
    def emphasis(country,number,values,columns):
        page=pdf[number-1]
        top=page.search_for(country)[0].y0
        spans=[s for b in page.get_text('dict')['blocks'] for line in b.get('lines',[]) for s in line['spans']
               if abs(s['bbox'][1]-top)<2 and s['text'].strip()]
        assert [s['text'].strip() for s in spans]==[country]+values
        return [int('Bold' in spans[i+1]['font']) for i in columns]
    for country in ('Czechia','Netherlands*','Singapore'):
        a=fields(country,30)
        b=fields(country,33)
        c=fields(country,40)
        assert len(a)==9 and len(b)==9 and len(c)==6
        flags=emphasis(country,30,a,range(4,7))+emphasis(country,33,b,range(3,6))
        yield [country]+a+b[:6]+c[1:3]+flags

def admissions():
    labels={'GY8':15,'GY6':18,'GY4':20,'LYC':21}
    with (cache/'EDCZAPPREG').open('rb') as f:
        book=load_workbook(f,read_only=True,data_only=True)
        may={n:r for n,r in enumerate(book['T1.1 Typ školy'].values,1) if n in labels.values()}
    agg={k:Counter() for k in labels}
    with (cache/'EDCZRES1').open('rb') as f:
        book=load_workbook(f,read_only=True,data_only=True)
        it=book['pz2026_kolo1'].values
        h=next(it)
        assert (h[31],h[33],h[34],h[87])==('KAPACITA','PŘIHLÁŠKY CELKEM','PŘIJATÍ','NEPŘIJATI - PŘIJAT NA VYŠŠÍ PRIORITU')
        seen=set()
        for row in it:
            assert row[0] not in seen and row[2:4]==(2026,1)
            seen.add(row[0])
            group=row[21]
            if group not in agg:continue
            c=agg[group]
            assert all(type(row[j]) is int and row[j]>=0 for j in [31]+list(range(33,45))+list(range(87,91)))
            c.update(day_programmes=int(row[27]=='den'),
                     first_excess=max(0,row[35]-row[31]),first_shortfall=max(0,row[31]-row[35]),
                     below_capacity=max(0,row[31]-row[34]),above_capacity=max(0,row[34]-row[31]),
                     programmes=1,capacity=row[31],applications=row[33],admitted=row[34],
                     first=row[35],first_admitted=row[40],higher=row[87],capacity_refusals=row[88],
                     conditions=row[89],waived=row[90],inconsistent=int(row[33]!=row[34]+sum(row[-4:])),
                     extra=row[34]+sum(row[-4:])-row[33],priority_errors=int(row[33]!=sum(row[35:40]) or row[34]!=sum(row[40:45])))
        assert len(seen)==6368
    for group,i in labels.items():
        c=agg[group]
        assert c['capacity']==may[i][3]
        assert c['first_excess']-c['first_shortfall']==c['first']-c['capacity']
        assert c['above_capacity']-c['below_capacity']==c['admitted']-c['capacity']
        yield [group,may[i][3],may[i][6],may[i][9]]+[c[k] for k in 'programmes capacity applications first admitted first_admitted higher capacity_refusals conditions waived inconsistent extra priority_errors day_programmes first_excess first_shortfall below_capacity above_capacity'.split()]

if __name__=='__main__':
    with (root/'first-inputs.csv').open() as f:
        for record in csv.DictReader(f):
            assert hashlib.sha256((cache/record['id']).read_bytes()).hexdigest()==record['sha256']
    save('pisa25.csv','system science reading mathematics computational_problem_solving science_change reading_change mathematics_change top_one_pct low_three_pct science_escs_variance_pct resilient_pct science_gap disadvantaged_change advantaged_change change_in_gap weekly_ai_pct assess_ai_in_class_pct science_change_sig reading_change_sig maths_change_sig disadvantaged_change_sig advantaged_change_sig gap_change_sig',pisa())
    save('schools-2026.csv','route may_capacity may_applications may_first programmes capacity applications first admitted first_admitted higher capacity_refusals conditions waived inconsistent extra priority_errors day_programmes first_excess first_shortfall below_capacity above_capacity',admissions())
