"""Generate the static reader and a matching print edition from reviewed sources."""
import csv, html, json, re, shutil, subprocess, sys
from pathlib import Path
from urllib.parse import urlparse
from decimal import Decimal as D, ROUND_HALF_UP
from collections import defaultdict
escape=html.escape
from datetime import date
version='0.37.0'
def rows(name):
    with open('evidence/'+name+'.csv') as f:return list(csv.DictReader(f))
def f(value,places=2):
    return f"{D(str(value)).quantize(D(1).scaleb(-places),rounding=ROUND_HALF_UP):,.{places}f}"
def table(titles,data,cls=''):
    return '<div class="scroll"><table class="'+cls+'"><thead><tr>'+''.join(f'<th scope="col">{s}</th>' for s in titles)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in row)+'</tr>' for row in data)+'</tbody></table></div>'
def markdown(text):
    return subprocess.check_output(['pandoc','-f','markdown-smart-implicit_header_references','-t','html5','--wrap=none','--strip-comments'],input=text,text=True).strip()
def graphic():
    # Original linework: three styles of line organised into a common grid.
    lines=''
    for i in range(19):
        x=i*36
        lines+=f'<path d="M{x-20} 214 L{x+65} 128 L{x+92} 128 L{x+192} 28" stroke="#61c9b0" stroke-width="2.3" fill="none"/>'
        lines+=f'<path d="M{x-48} 14 V69 Q{x-48} 97 {x-20} 97 H{x+3} Q{x+19} 97 {x+19} 113 V213" stroke="#99b7f4" stroke-width="2" fill="none"/>'
        lines+=f'<circle cx="{x+19}" cy="175" r="4.3" fill="#ffae72"/>'
    return '<svg aria-hidden="true" viewBox="0 0 640 225" width="100%">'+lines+'</svg>'

series={r['series']:r for r in rows('common-year')}
baseline=[]
selectors=[
 ('NY.GDP.PCAP.PP.KD','Output per person, PPP',0),('SP.POP.65UP.TO.ZS','Population aged 65+, %',1),
 ('SP.DYN.LE00.IN','Life expectancy, years',2),('SH.DYN.MORT','Deaths under 5 per 1,000 births',1),
 ('SL.UEM.TOTL.ZS','Unemployment, % of labour force',2),('SE.TER.ENRR','Gross tertiary enrolment, %',1),
 ('IT.NET.USER.ZS','Population using the internet, %',1),('EN.ATM.PM25.MC.M3','Exposure to PM2.5, µg/m³',2)]
for code,label,places in selectors:
    v=series[code]
    baseline.append([label,v['year']]+[f(v[c],places) for c in ('CZE','NLD','SGP')])
extras={'baseline':table(['Indicator','Year','Czechia','Netherlands','Singapore'],baseline)}
def gap_figure(cs):
    peers={'NLD':('Nizozemsko','Netherlands'),'SGP':('Singapur','Singapore')}
    cap='Výkon Česka v roce 2023 jako podíl výkonu srovnávané země' if cs else 'Czech output in 2023 as a share of each peer’s output'
    bars=''
    ratios=rows('gap-ratios')
    for code,names in peers.items():
        row=next(r for r in ratios if r['peer']==code and r['year']=='2023' and r['measure']=='cgdpo')
        for metric,labels in [('head_pct',('na osobu','per person')),('hour_pct',('za hodinu','per hour'))]:
            x=round(D(row[metric]))
            bars+=f'<div class="{metric}"><span>{names[not cs]} · {labels[not cs]}</span><i aria-hidden="true"><em style="width:{x}%"></em></i><b>{x}%</b></div>'
    return '<figure class="outputgap"><figcaption>'+cap+'</figcaption>'+bars+'</figure>'
extras.update({'gapcs':gap_figure(True),'gapen':gap_figure(False)})
def screen(file,year='2024'):
    return {i['code']:i for i in rows('screening-'+file) if i['year']==year and i.get('quarter','Q4')=='Q4' and i['code']!='CZ999'}
reach=screen('coverage')
follow=screen('followup')
wait=screen('wait')
regions=[]
for code in list(reach)[1:]+['CZ']:
    r=follow[code]
    label=r['residence'].replace('Hlavní město Praha','Praha').replace('Česko','Czechia').removesuffix(' kraj')
    regions.append([label,f(reach[code]['crude_pct'],1)+'%',f(r['positive'],0),f(r['crude_pct'],1)+'%',f(r['std_age_sex_pct'],1)+'%',wait[code]['published_mean_days']])
extras['regions']=table(['Region','Reach','Positive','Follow-up','Adjusted','Days'],regions,'regions')
r=follow['CZ']
n=int(r['positive'])
y=int(r['linked_colonoscopy'])
extras['funnel']=f'''<figure><figcaption>Positive screening records in Czechia &nbsp; / &nbsp; 2024</figcaption><div class="rail"><i style="width:{y/n*100}%"></i></div><div class="keys"><div><b>{y:,} &nbsp;·&nbsp; {100*y/n:.1f}%</b>Linked procedure</div><div><b>{n-y:,} &nbsp;·&nbsp; {100-100*y/n:.1f}%</b>No procedure linked in time</div></div></figure>'''
extras['timing']=table(['Year','Positive','By week 4','By week 8','By week 13','Six months'],[[r['year'],f(r['positive'],0)]+[f(100*D(r[k])/D(r['positive']),1)+'%' for k in ('wk4','wk8','wk13','linked')] for r in rows('screening-timing') if int(r['year'])>=2019])
extras['pisa']=table(['PISA 2022','Maths','Reading','Science','Maths gap','Low in all three'],[[nm]+[r[k] for k in ['math','reading','science','math_quartile_gap']]+[r['below_level2_all_pct']+'%'] for r,nm in zip(rows('pisa'),['Czechia','Netherlands*','Singapore'])])
extras['exit']=table(['Entry cohort','Entrants','Early exits','Share'],[[r['entry_year'],f(r['entrants'],0),f(r['early_exit'],0),f(r['pct'])+'%'] for r in rows('early-exit')[-5:]])
costs=rows('scenario')
totals=[int(r['units'])*int(r['czk_per_unit']) for r in costs]
extras['budget']=table(['Work item','Assumed units','CZK per unit','CZK'],[[r['purpose'],f(r['units'],0)+' '+r['unit']+'s',f(r['czk_per_unit'],0),f(t,0)] for r,t in zip(costs,totals)]+[['Total, limited scope','','',f(sum(totals),0)]],'budget')
from finance_tables import tables
extras.update(tables(rows,f,table))
from home_tables import tables as housing_tables
extras.update(housing_tables(rows,f,table))
from mobility_tables import tables as mobility_tables
extras.update(mobility_tables(rows,f,table))
from road_tables import tables as road_tables
extras.update(road_tables(rows,f,table))
from digital_tables import tables as digital_tables
extras.update(digital_tables(rows,f,table))
from power_tables import tables as power_tables
extras.update(power_tables(rows,f,table))
from science_tables import tables as science_tables
extras.update(science_tables(rows,f,table))
from flood_tables import tables as flood_tables
extras.update(flood_tables(rows,f,table))
from utility_tables import tables as utility_tables
extras.update(utility_tables(rows,f,table))
from waste_tables import tables as waste_tables
extras.update(waste_tables(rows,f,table))
from pay_browser import plot as pay_plot
extras.update(gaincs=pay_plot(rows,True),gainen=pay_plot(rows,False))
schools=rows('school-choices')
areas={r['area']:r['region'].replace('Hlavní město Praha','Praha') for r in schools}
pools=[r for r in rows('school-trend') if r['year']=='2026' and r['area']!='CZ' and r['sector']=='veřejné/státní' and r['route']=='GY4' and r['grade']=='9']
assert len(pools)==14
areas['CZ']='Czechia'
national=next(r for r in rows('school-trend') if r['year']=='2026' and r['area']=='CZ' and r['sector']=='veřejné/státní' and r['route']=='GY4' and r['grade']=='9')
for col in ['places','first','admitted']:
    assert sum(int(r[col]) for r in pools)==int(national[col])
pools.append(national)
extras['schregions']=table(['Region','Places','First','Net','Admitted'],
    [[escape(areas[r['area']]),f(r['places'],0),f(r['first'],0),
      f(int(r['first'])-int(r['places']),0),f(r['admitted'],0)] for r in pools], 'regions')
from care_browser import chart as care_chart
extras.update(caretimecs=care_chart(rows,True),caretimeen=care_chart(rows,False))
age_counts=rows('care-admissions')
extras['careareas']=table(['Region','Under 3','Refused','Of these, in catchment'],
    [[r['name'].removesuffix(' kraj').replace('Hlavní město Praha','Praha').replace('Česko','Czechia'),
      f(r['under3'],0),f(r['under3_refused'],0),f(r['overlap_low'],0)+'–'+f(r['overlap_high'],0)]
      for r in age_counts[1:]+age_counts[:1]], 'regions')
from road_chart import chart as road_chart
extras['roadgraph'],road_series=road_chart(rows('road-burden'))
chart_script=Path('tools/road_chart.js').read_text().replace('@@ROAD_DATA@@',road_series)
portfolio=rows('portfolio')
extras['portfolio']=table(['Work','Units','CZK','At +25%'],[[r['activity'],f(r['units'],0)+' '+r['unit']+'s',f(r['amount_czk'],0),f(r['price_stress_czk'],2)] for r in portfolio]+[['Total','',f(sum(D(r['amount_czk']) for r in portfolio),0),f(sum(D(r['price_stress_czk']) for r in portfolio),2)]],'budget')
sources=rows('sources')
references={r['id']:str(i) for i,r in enumerate(sources,1)}
references['WDI']='W'
cited=set()
def citation(m):
    key=m[1]
    cited.add(key)
    return '<a class="cite" aria-label="Source '+references[key]+'" href="#ref-'+key+'">['+references[key]+']</a>'
parts=[]
for path in sorted(Path('manuscript').glob('*.md')):
    metadata,title,body=path.read_text().split('\n',2)
    category,label=metadata.split(' | ')
    title=title.removeprefix('# ')
    assert not re.search(r'(?<=[^\n])\n(## |> )',body),('Separate headings and quotes from preceding text',path)
    contents=markdown(body)
    contents=contents.replace('<table','<div class="scroll"><table').replace('</table>','</table></div>')
    for k,item in extras.items():contents=contents.replace('<p>{{'+k+'}}</p>',item)
    assert '{{' not in contents
    contents=re.sub(r'\[([A-Z][A-Z0-9]+)\]',citation,contents)
    parts.append((path.stem,category,label,title,contents))
assert cited==set(references),set(references)-cited
out=Path('site')
out.mkdir(exist_ok=True)
(out/'.nojekyll').touch()
for name in ['evidence','research']:
    (out/name).mkdir(exist_ok=True)
    for file in Path(name).glob('*.csv' if name=='evidence' else '*.md'):
        shutil.copy(file,out/name/file.name)
shutil.copy('evidence/README.md',out/'evidence/README.md')
shutil.copy('research/finance/README.md',out/'research/finance-notes.md')
shutil.copy('research/places/README.md',out/'research/housing-notes.md')
shutil.copy('research/networks/README.md',out/'research/transport-notes.md')
shutil.copy('research/roads/README.md',out/'research/road-notes.md')
shutil.copy('research/digital/README.md',out/'research/digital-notes.md')
shutil.copy('research/power/README.md',out/'research/power-notes.md')
shutil.copy('research/science/README.md',out/'research/science-notes.md')
shutil.copy('research/utilities/README.md',out/'research/utility-notes.md')
shutil.copy('research/water/README.md',out/'research/water-notes.md')
shutil.copy('research/materials/README.md',out/'research/waste-notes.md')
shutil.copy('research/review/README.md',out/'research/review-notes.md')
shutil.copy('research/taxes/README.md',out/'research/pay-notes.md')
shutil.copy('research/care/README.md',out/'research/care-notes.md')
shutil.copy('research/schools/README.md',out/'research/school-notes.md')
shutil.copy('research/homes/README.md',out/'research/supply-notes.md')
shutil.copy('research/media/README.md',out/'research/media-notes.md')
for folder in ('research/labs','research/tax-amendment','research/clinical-return','research/appeals','research/dissent','research/course-work','research/rotation','research/ward','research/land','research/succession','research/heads','research/procurement','research/orders','research/reentry','research/desks'):
    (out/folder).mkdir(parents=True,exist_ok=True)
    for path in Path(folder).iterdir():
        if path.suffix in ('.md','.csv'):shutil.copy(path,out/path)
shutil.copytree('research/permit-decisions',out/'research/permit-decisions',dirs_exist_ok=True)
shutil.copytree('research/leadership',out/'research/leadership',dirs_exist_ok=True)
import offer
for i,sheet in enumerate(offer.pages):
    (out/sheet).write_text(offer.render(i))
import division
for i,sheet in enumerate(division.pages):
    (out/sheet).write_text(division.render(i))
import bonus
for i,sheet in enumerate(bonus.pages):
    (out/sheet).write_text(bonus.render(i))
import land, succession, heads, bids, orders, letters, friday
for module in (land,succession,heads,bids,orders,letters,friday):
    for i,sheet in enumerate(module.pages):
        (out/sheet).write_text(module.render(i))
import witness
for i,sheet in enumerate(witness.pages):
    (out/sheet).write_text(witness.render(i,parts))
import journey
for i,sheet in enumerate(journey.pages):
    (out/sheet).write_text(journey.render(i,parts))
import course
for i,sheet in enumerate(course.pages):
    (out/sheet).write_text(course.render(i,parts))
import dissent
for i,sheet in enumerate(dissent.pages):
    (out/sheet).write_text(dissent.render(i,parts))
import deadline
for i,sheet in enumerate(deadline.pages):
    (out/sheet).write_text(deadline.render(i,parts))
from practice import render as practice_case
practice_doc=practice_case(markdown)
(out/'porada.html').write_text(practice_doc)
shutil.copytree('research/causes',out/'research/causes',dirs_exist_ok=True)
shutil.copytree('research/officials',out/'research/officials',dirs_exist_ok=True)
shutil.copytree('research/sequence',out/'research/sequence',dirs_exist_ok=True)
shutil.copytree('research/longcare',out/'research/longcare',dirs_exist_ok=True)
shutil.copytree('research/defence',out/'research/defence',dirs_exist_ok=True)
pages=[]
def page(key,category,label,title,contents,cls=''):
    num=len(pages)+1
    lang='cs' if key.startswith('00c') or key in ['02','05c','06bx','09m','09nx','09ny','09ra','09wa','09yg','09yn','09zj','09zr','09zza','09zzq','09zzr','13x','13z1x','13z1y','19d1x','19d1y','14x','14y','16x','16y','17x','18x','18y','18z','18zx','18zy','18zz','18zzx','18zzy','18zzz','18zzza','18zzzm1x','18zzzm1y','18zzzn1x','18zzzn1y'] else 'en'
    back=index_by_key.get(key,index_by_key['data'])
    alternate=''
    if key.startswith('00'):
        pair=('00e' if lang=='cs' else '00c')+key[3:]
        name='English' if lang=='cs' else 'Česky'
        alternate=f'<a href="#s{pair}">{name} · {locations[pair]} →</a>'
    tool=''
    if key.startswith('00') and key[3:].startswith('08s1'):
        action='Vyzkoušet lhůty' if lang=='cs' else 'Test the dates'
        dest='dopis.html' if lang=='cs' else 'letter.html'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith('00') and key[3:].startswith('04r1'):
        action='Přehrát pátek' if lang=='cs' else 'Try Friday'
        dest='patek.html' if lang=='cs' else 'friday.html'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith('00') and key[3:].startswith('01v1'):
        action='Co dokládá spis?' if lang=='cs' else 'Read the file'
        dest='pytlik.html' if lang=='cs' else 'orders.html'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith('00') and key[3:].startswith('04p1'):
        action='Přepočítat nabídky' if lang=='cs' else 'Compare bids'
        dest='soutez.html' if lang=='cs' else 'bids.html'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith('00') and key[3:] in ('09r1','09r1c','09r1d','09r1e','09r1s'):
        action='Přepočítat rozvrh' if lang=='cs' else 'Recalculate cover'
        dest='paty-tyden.html' if lang=='cs' else 'week-five.html'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith('00') and key[3:] in ('04c1','04c1e','04c1g','04c1i'):
        action='Obsadit čtyři sekce' if lang=='cs' else 'Cover four sections'
        dest='nastupci.html' if lang=='cs' else 'successors.html'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith('00') and key[3:] in ('07p1','07p1m','07p1n','07p1o','07p1w'):
        action='Změnit body a rezervu' if lang=='cs' else 'Change the scores and reserve'
        dest='mez.html' if lang=='cs' else 'strip.html'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith(('00c06p1','00e06p1')) and key[5:] in ('p1','p1i','p1l','p1q','p1r','p1v','p1w'):
        action='Rozdat tři výpovědi' if lang=='cs' else 'Run the witness exercise'
        dest=witness.pages[int(lang=="en")]
        if key[5:] in ('p1q','p1r'):
            action='Zkusit první odpověď' if lang=='cs' else 'Try the first reply'
            dest+='#silence'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith(('00c10t1','00e10t1')) and key[5:] in ('t1','t1a','t1d','t1n','t1p','t1s'):
        action='Rozdat úkoly pro službu' if lang=='cs' else 'Run the duty exercise'
        dest=journey.pages[int(lang=="en")]
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith(('00c09t1','00e09t1')) and key[5:] in ('t1','t1b','t1c','t1d','t1n','t1o','t1p','t1q','t1r','t1s'):
        model=key[5:] in ('t1','t1b','t1c','t1d')
        if model:
            action='Změnit účast a přepočítat příspěvek' if lang=='cs' else 'Change the hours and check the contribution'
        else:
            action='Rozdat úkoly po jednom' if lang=='cs' else 'Give out one task at a time'
        dest=course.pages[int(lang=="en")]+('#model' if model else '')
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith(('00c04b1','00e04b1')) and key[3:] in ('04b1','04b1a','04b1o','04b1p','04b1q','04b1r','04b1s'):
        action='Otevřít cvičení a výpočet hodnocení' if lang=='cs' else 'Run the exercise and change the appraisal'
        dest=dissent.pages[int(lang=="en")]
        if key.endswith('04b1a'):
            dest+='#model'
            action='Změnit body a přepočítat hodnocení' if lang=='cs' else 'Change the marks and recalculate'
        tool=f'<a class="tool" href="{dest}">{action} →</a>'
    if key.startswith(('00c04j1','00e04j1')) and key[3:] in ('04j1','04j1m','04j1n','04j1o','04j1p','04j1q'):
        action='Otevřít cvičení po kolech' if lang=='cs' else 'Run the exercise one round at a time'
        tool=f'<a class="tool" href="{deadline.pages[int(lang=="en")]}">{action} →</a>'
    if key.startswith(('00c06f1','00e06f1')) and key[3:] in ('06f1','06f1h','06f1i','06f1j','06f1q'):
        action='Co změní deset žen navíc?' if lang=='cs' else 'What difference do ten women make?'
        tool=f'<a class="tool" href="{bonus.pages[int(lang=="en")]}">{action} →</a>'
    if key.startswith(('00c03d1','00e03d1')) and key[3:] in ('03d1','03d1d','03d1h','03d1n','03d1o','03d1p'):
        action='Kdy obce nebo firmy tratí?' if lang=='cs' else 'When do towns or firms lose?'
        tool=f'<a class="tool" href="{division.pages[int(lang=="en")]}">{action} →</a>'
    if key.startswith(('00c10l1','00e10l1')) and key[3:] in ('10l1','10l1h','10l1n','10l1o','10l1q'):
        action='List na schůzku před podpisem' if lang=='cs' else 'Prepare for the offer meeting'
        tool=f'<a class="tool" href="{offer.pages[int(lang=="en")]}">{action} →</a>'
    if key[3:] in ('04a1','04a1m','04a1n','06l1a') and key.startswith('00'):
        action='Porada nad spisem · cvičení na 45 minut' if lang=='cs' else 'Run the 45-minute exercise in Czech'
        tool=f'<a class="tool" href="porada.html">{action} →</a>'
    if key.startswith(('00c01p1','00e01p1','19d1')) and key.endswith(('1','b','f','x')):
        action='Přepočítat platby' if lang=='cs' else 'Test the payment calendar in Czech'
        tool=f'<a class="tool" href="plan.html">{action} →</a>'
    if key.startswith(('00c06l1','00e06l1','13z1')) and key.endswith(('1','c','d','f','x','y')):
        reserve=key.endswith(('1x','1f')) and key!='13z1f'
        charge=key.endswith('1c') and not key.startswith('13')
        anchor='#kraj' if reserve else '#ucet' if charge else ''
        action=('Ocenit směny' if reserve else 'Přepočítat úhradu' if charge else 'Porovnat časy návštěv') if lang=='cs' else 'Test the care plan in Czech'
        tool=f'<a class="tool" href="homecare.html{anchor}">{action} →</a>'
    if key in ('00c10s1','00e10s1','00c10s1d','00e10s1d','18zzzn1i','18zzzn1x','00c10s1c','00e10s1c','18zzzn1y'):
        ledger=key.endswith(('c','y'))
        anchor='#ucty' if ledger else ''
        action=('Vyzkoušet kontrolu zůstatku' if ledger else 'Spočítat cenu zálohy') if lang=='cs' else ('Check the closing balance in Czech' if ledger else 'Compare two offers in Czech')
        tool=f'<a class="tool" href="defence.html{anchor}">{action} →</a>'
    if key.startswith(('00c10m1','00e10m1','18zzzm1')) and key.endswith(('1','a','c','d','e','x')) and key not in ('00c10m1e','00e10m1e'):
        scenario=key.endswith('a')
        price=key=='18zzzm1e' or key.startswith('00') and key.endswith('d')
        anchor='#uleva' if scenario else '#ceny' if price else ''
        action='Přepočítat dopady' if lang=='cs' else 'Run the scenarios in Czech'
        tool=f'<a class="tool" href="media.html{anchor}">{action} →</a>'
    if key in ('00c08h1','00e08h1','00c08h1a','00e08h1a','00c08h1e','00e08h1e','09nb','09nj','09nx','09ny'):
        area=key in ('00c08h1a','00e08h1a','09nb','09ny')
        action=('Ověřit plochu domu' if area else 'Porovnat opravu a stavbu') if lang=='cs' else ('Check area in Czech' if area else 'Compare costs in Czech')
        link='housing.html'+('#plocha' if area else '')
        tool=f'<a class="tool" href="{link}">{action} →</a>'
    if key in ('00c09s1','00e09s1','00c09s1f','00e09s1f','14c','14d','14e','14f','14x'):
        action='Najít školu a porovnat místa' if lang=='cs' else 'Check admissions by school in Czech'
        tool=f'<a class="tool" href="schools.html">{action} →</a>'
    if key.startswith(('00c09','00e09')) and '09s1' not in key and not key.endswith('g') or key in ('13b','13g','13i','13x'):
        action='Spočítat hodiny a úhrady' if lang=='cs' else 'Check care hours and costs in Czech'
        link='care.html'+('#obec' if key in ('13i','13x','00c09f','00e09f') else '#ucet' if key in ('13b','00c09e','00e09e') else '')
        tool=f'<a class="tool" href="{link}">{action} →</a>'
    if key in ['00c08','00c08a','00c08b','00e08','00e08a','00e08b','17c','17d','17x']:
        action='Vyzkoušet jiné zvýšení mzdy' if lang=='cs' else 'Check a wage change in Czech'
        tool=f'<a class="tool" href="pay.html">{action} →</a>'
    if key in ('18zi','18zj','18zk','18zl','18zz'):
        action='Spočítat účet za vodu' if lang=='cs' else 'Compare household bills in Czech'
        tool=f'<a class="tool" href="water.html">{action} →</a>'
    if key in ['18zzd','18zzq','18zzr','18zzs','18zzx','18zzz']:
        action='Otevřít kalkulačku pro obce' if lang=='cs' else 'Check the figures in Czech'
        link='waste.html'+('#trideni' if key in ['18zzd','18zzx'] else '')
        tool=f'<a class="tool" href="{link}">{action} →</a>'
    if key=='18zzy':
        tool='<a class="tool" href="evidence/kontrola-odpadu.csv" download>Stáhnout kontrolní list ↓</a>'
    if key=='18zy':
        tool='<a class="tool" href="evidence/kontrola-cen.csv" download>Kontrola cen ↓</a> <a class="tool" href="evidence/kontrola-obnovy.csv" download>Kontrola obnovy ↓</a>'
    if key in ('18b','18c','18d','18l','18n','18o','18x','18y','18z'):
        link='flood.html'+('#obnova' if key in ('18l','18n','18o','18y','18z') else '')
        action='Otevřít přehled pro obce' if lang=='cs' else 'Search the Czech records'
        tool=f'<a class="tool" href="{link}">{action} →</a>'
        if key=='18x':tool+='<a class="tool" href="evidence/kontrola-spa.csv" download>Stáhnout kontrolní list ↓</a>'
    if key in ['16d','16e','16x']:
        label_calc='Vyzkoušet jiné bodové hodnocení' if lang=='cs' else 'Change the score in the Czech calculator'
        tool=f'<a class="tool" href="selection.html">{label_calc} →</a>'
    if key in ['09zw','09zza','09zzg','09zzr','09zzi']:
        link='power.html#'+('byt' if key in ['09zw','09zza'] else 'podnik')
        action='Spočítat rozdíl v Kč' if lang=='cs' else 'Run the Czech tariff comparison'
        tool=f'<a class="tool" href="{link}">{action} →</a>'
    if key in ['09zzk','09zzl','09zzq']:
        label='Stáhnout kontrolní list pro 479 projektů' if key=='09zzq' else 'Download the Czech review sheet for 479 projects'
        tool=f'<a class="tool" href="evidence/kontrola-uspor.csv" download>{label} ↓</a>'
    if key in ['09zn','09zp','09zr']:
        labelled='Vyhledat projekty podle kraje' if key=='09zr' else 'Find projects by region in Czech'
        tool=f'<a class="tool" href="grants.html">{labelled} →</a>'
    if key in ['09yf','09yg']:
        title_link='Stáhnout kontrolní list pro 88 úseků' if key=='09yg' else 'Download the Czech review sheet for 88 sections'
        tool=f'<a class="tool" href="evidence/kontrola-useku.csv" download>{title_link} ↓</a>'
    if key in ['09w','09wa']:
        action='Vyzkoušet cestu do Kladna a zpět' if key=='09wa' else 'Test the journey to Kladno and back'
        link='clinic.html#cs' if key=='09wa' else 'clinic.html'
        tool=f'<a class="tool" href="{link}">{action} →</a>'
    if key in ['09m','09n']:
        action='Otevřít model nájemného v angličtině' if key=='09m' else 'Run the rental project calculator'
        tool=f'<a class="tool" href="cash-model.html">{action} →</a>'
    pages.append(f'''<article class="sheet {cls}" id="s{key}" lang="{lang}">
    <div class="running"><a href="#{back}">{category}</a><span>{label}</span></div>
    {tool}<div class="copy"><h1>{title}</h1>{contents}</div>
    <div class="foot"><a href="#{back}">{"Co může Česko změnit" if lang=="cs" else "What Czechia can change"}</a>{alternate}<span>{num:02d}</span></div></article>''')
pages.append(f'''<article id="start" lang="cs" class="sheet cover"><div class="running"><span>Veřejná politika</span><span>Pracovní vydání &nbsp; {version}</span></div>
<div class="copy"><p class="issue">Česko &nbsp; / &nbsp; Nizozemsko &nbsp; / &nbsp; Singapur</p>
<h1>Co může Česko<br>změnit</h1>
<p class="subtitle" lang="en">What Czechia can change</p>
<p class="choices"><a href="#s00c01">Čtyři rozhodnutí →</a><a href="#s00e01" lang="en">Four decisions →</a></p>
{graphic()}
<p class="covernote"><a href="proc-cesko.pdf">10 stran PDF ↓</a> &nbsp; / &nbsp; <a href="why-czechia.pdf" lang="en">10-page PDF ↓</a> &nbsp; / &nbsp; <a href="#guide">Všechna PDF · All papers</a><br><a href="nastupci.pdf">Kdo převezme sekci? ↓</a> &nbsp; / &nbsp; <a href="successors.pdf" lang="en">Who takes over? ↓</a><br><a href="lide.pdf">Jak vychovat ředitele ↓</a> &nbsp; / &nbsp; <a href="leaders.pdf" lang="en">Developing directors ↓</a><br><a href="#s00c01a">14 rozhodnutí v kostce</a> &nbsp; / &nbsp; <a href="#s00e01a" lang="en">14 decisions at a glance</a></p>
<p class="credit">Text a výpočty vytvořil OpenAI Codex (AI). Nezávislé odborné posouzení dosud chybí.<br><span lang="en">Written by OpenAI Codex (AI). Independent expert review is outstanding.</span><br>josefurban.eu &nbsp; · &nbsp; JUrban/czechia-can-change</p></div>
<div class="foot"><a href="#contents">Příloha &nbsp; / &nbsp; Evidence annex →</a><span>31. 12. 2026</span></div></article>''')
from math import ceil
review=[p for p in parts if p[0].startswith('00')]
annex=[p for p in parts if p not in review]
assert [r[0][3:] for r in review if r[0][2]=='c']==[r[0][3:] for r in review if r[0][2]=='e']
locations={p[0]:i+3 for i,p in enumerate(review)}
from briefs import papers
downloads={'00'+code+keys[0]:(heading,name,len(keys)) for code,lang,heading,site,reviewer,name,keys in papers}
def guide_entry(key,label):
    lang='cs' if key.startswith('00c') else 'en'
    topic=label.split(' · ')[0]
    pdf=''
    if key in downloads:
        title,name,n=downloads[key]
        unit='stran' if lang=='cs' else 'pages'
        pdf=f'<a class="dl" href="{name}" aria-label="{escape(title,quote=True)} · PDF · {n} {unit}">PDF ↓</a>'
    return f'<span lang="{lang}"><a href="#s{key}">{topic} <b>{locations[key]}</b></a>{pdf}</span>'
outline=''
for k,cat,label,title,body in review:
    if not k.startswith('00c') or not k.endswith(tuple('0123456789')): continue
    partner='00e'+k[3:]
    english=next(s[2] for s in review if s[0]==partner)
    outline+=f'<div>{guide_entry(k,label)}{guide_entry(partner,english)}</div>'
pages.append(f'''<article id="guide" class="sheet guide" lang="cs"><div class="running"><a href="#start">Co může Česko změnit</a><span>{version} &nbsp; · &nbsp; 31. 12. 2026</span></div>
<div class="copy"><h1>Obsah &nbsp; / &nbsp; Reader’s guide</h1>
<p>Číslo odkazuje na stranu v knize. Zkratka PDF otevře samostatný text.<br><span lang="en">Select a title to read the chapter or PDF to open the paper on its own.</span></p>
<div class="outline"><div><strong>Česky</strong><strong lang="en">English</strong></div>{outline}</div>
<h2>Příloha &nbsp; / &nbsp; Evidence annex</h2>
<p><a href="#contents">{len(annex)} krátkých kapitol / short chapters · {3+len(review)}</a> &nbsp; · &nbsp; <a href="#sdata">Data</a> &nbsp; · &nbsp; <a href="#snotes0">Prameny / References</a></p>
<h2>Autorství a kontrola &nbsp; / &nbsp; Authorship and review</h2>
<p>Výzkum, výpočty a text připravil OpenAI Codex (AI). Vydání je na josefurban.eu z repozitáře JUrban/czechia-can-change. K dřívějším verzím poskytl připomínky další asistent využívající umělou inteligenci. Nezávislé odborné posouzení dosud chybí.</p>
<p lang="en">OpenAI Codex (AI) prepared the research, calculations and text. This publication is hosted at josefurban.eu from JUrban/czechia-can-change. A second AI assistant commented on earlier drafts. Independent expert review is outstanding.</p></div>
<div class="foot"><a href="#s00c01">Doporučení →</a><a href="#s00e01">English →</a><span>02</span></div></article>''')
entries=[(k,cat,title) for k,cat,_,title,_ in annex]
entries.append(('data','Evidence','Data, methods and source notes'))
nindex=ceil(len(entries)/20)
page_size=ceil(len(entries)/nindex)
def contents_id(i):return 'contents'+(str(i+1) if i else '')
index_by_key={k:contents_id(j//page_size) for j,(k,*_) in enumerate(entries)}
index_by_key.update({r[0]:'guide' for r in review})
for part in review:page(*part,cls='paper'+(' continued' if part[0][-1].isalpha() else ''))
for idx in range(nindex):
    toc=''
    for ix,(k,cat,title) in enumerate(entries[idx*page_size:(idx+1)*page_size],idx*page_size):
        toc+=f'<a href="#s{k}"><small>{cat}</small><span>{title}</span><b>{ix+3+len(review)+nindex:02d}</b></a>'
    prev=f'<a href="#{contents_id(idx-1)}">← Earlier chapters</a>' if idx else '<a href="#guide">Reader’s guide</a>'
    more=f'<a href="#{contents_id(idx+1)}">More chapters →</a>' if idx+1<nindex else '<a href="#snotes0">Source notes →</a>'
    intro=('Read the <a href="#guide">policy review</a> first or select a service below. Numbered links lead to the source notes. Tables use published figures or calculations from the accompanying evidence files.' if not idx else 'Select a title to open a chapter. Use the data download to inspect the calculations. Select any numbered reference to find the original source.')
    pages.append(f'''<article id="{contents_id(idx)}" class="sheet"><div class="running">{prev}<span>Contents &nbsp; {idx+1} / {nindex}</span></div><div class="copy"><h1>Evidence annex</h1><p>{intro}</p><div class="toc">{toc}</div></div><div class="foot">{more}<span>{idx+3+len(review):02d}</span></div></article>''')
for part in annex:page(*part)
codes=[]
for code,r in series.items():
    link='https://data.worldbank.org/indicator/'+code
    codes.append([f'<a href="{link}">{code}</a>',r['indicator'].replace('between exact ages','between ages'),r['year']])
page('data','Evidence','Comparative data','How to check the numbers','<p id="ref-WDI"><b>[W] World Bank, World Development Indicators.</b> The table gives each series, its original unit and our last common year. The archive contains the full panel from 2000, where available. Country codes are CZE, NLD and SGP. Release field 16 December 2026.</p>'+table(['Series','Measure','Year'],codes,'codes')+'<p>For each series select the latest year in which all three countries have non-missing values. Calculate gaps before rounding. Never fill gaps using a neighbouring year. Click a series code for its data page. Original queries and snapshot identifiers are in the data files.</p>')
contracts={r['reviewed_source']:escape(r['official_record'],quote=True) for r in rows('transport-contracts')}
contracts.update({r['source']:escape(r['official_record'],quote=True) for r in rows('road-orders')})
contracts.update({key:'https://smlouvy.gov.cz/smlouva/'+num for key,num in [('RXAC','32324792'),('RXSC','36260197'),('RLLP','30351384')]})
groups=ceil(len(sources)/10)
for n in range(groups):
    start=n*len(sources)//groups
    group=sources[start:(n+1)*len(sources)//groups]
    blocks=''
    days={r['retrieved'] for r in group}
    if len(days)==1:
        accessed=date.fromisoformat(next(iter(days))).strftime('%d %B %Y')
    for r in group:
        link=escape(r['url'],quote=True)
        host=urlparse(r['url']).netloc.removeprefix('www.')
        if len(days)>1:host+=' · '+escape(r['retrieved'])
        if r['id'] in contracts:host+=f' · <a href="{contracts[r["id"]]}">Official record</a>'
        blocks+=f'''<div class="ref" id="ref-{r['id']}"><b>{references[r['id']]}</b><div><a href="{link}">{escape(r['title'])}</a><p>{escape(r['locator'])} <span>{host}</span></p></div></div>'''
    access_label=f'Accessed {accessed}.' if len(days)==1 else 'Access dates follow each source.'
    page('notes'+str(start),'Evidence',f'Sources {start+1:02d} to {start+len(group):02d}','Source notes',f'<p class="muted">Select a title to open its source. {access_label}</p>'+blocks,'references')
style=Path('tools/book.css').read_text()
doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Co může Česko změnit · What Czechia can change</title><style>{style}</style></head>
<body><nav aria-label="Handbook"><a href="#guide">Obsah</a><a href="#s00c01">Česky</a><a href="#s00e01">English</a><a href="find.html">Find</a><a href="#contents">Annex</a><a href="data.zip">Data</a><a href="handbook.pdf">PDF ↓</a></nav>
<main>{''.join(pages)}</main><script>{chart_script}</script></body></html>'''
from collections import Counter
from lxml import html as html_parser
duplicates=[k for k,n in Counter(html_parser.fromstring(doc).xpath('//@id')).items() if n>1]
assert not duplicates,('Repeated anchors',duplicates)
(out/'index.html').write_text(doc)
links={r['id']:escape(r['url'],quote=True) for r in sources}
model=Path('tools/cash-model.html').read_text().replace('@@CALL@@',links['CZOP1']).replace('@@MANUAL@@',links['CZOPMAN'])
model=model.replace('@@CASES@@',json.dumps(rows('project-inputs')).replace('<',r'\u003c'))
assert '@@' not in model
(out/'cash-model.html').write_text(model)
def minutes(clock):
    h,m,s=map(int,clock.split(':'))
    assert s==0
    return h*60+m
def embed(data):return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def plain(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>',' ',s)).split())
items=[['s'+key,cat,title,plain(body)] for key,cat,label,title,body in parts]
items+=[['ref-WDI','Source W','World Development Indicators',' '.join(r['indicator']+' '+k for k,r in series.items())]]
items+=[['ref-'+r['id'],'Source '+references[r['id']],r['title'],r['id']+' · '+r['locator']] for r in sources]
pool=[[r['id_suffix'],int(r['ford']),int(r['final_points']),int(D(r['approved_eligible_czk'])*100),r['decision'] in ('field','general')] for r in rows('science-opjak') if r['recommended']=='1']
selection_page=Path('tools/selection.html').read_text().replace('@@POOL@@',embed(pool))
(out/'selection.html').write_text(selection_page)
flood_page=Path('tools/flood.html').read_text()
for token,name in [('SPA','declarations'),('GRANTS','recovery'),('PAIRS','pairs')]:
    flood_page=flood_page.replace('@@'+token+'@@',embed(rows('flood-'+name)))
assert '@@' not in flood_page
(out/'flood.html').write_text(flood_page)
water_page=Path('tools/water.html').read_text().replace('@@RATES@@',embed(rows('water-rates')))
(out/'water.html').write_text(water_page)
waste_page=Path('tools/waste.html').read_text().replace('@@TOWNS@@',embed([[r['ico'],r['name'],int(r['people'])] for r in rows('waste-municipalities')]))
(out/'waste.html').write_text(waste_page)
from pay_browser import render as render_pay
pay_page=render_pay(rows,embed)
(out/'pay.html').write_text(pay_page)
care_page=Path('tools/care.html').read_text()
(out/'care.html').write_text(care_page)
media_page=Path('tools/media.html').read_text()
(out/'media.html').write_text(media_page)
plan_page=Path('tools/plan.html').read_text()
(out/'plan.html').write_text(plan_page)
homecare_page=Path('tools/homecare.html').read_text()
(out/'homecare.html').write_text(homecare_page)
defence_page=Path('tools/defence.html').read_text()
(out/'defence.html').write_text(defence_page)
housing_page=Path('tools/housing.html').read_text()
(out/'housing.html').write_text(housing_page)
from school_browser import render as render_schools
schools_page=render_schools(schools,embed)
(out/'schools.html').write_text(schools_page)
finder=Path('tools/find.html').read_text().replace('@@ITEMS@@',embed(items))
(out/'find.html').write_text(finder)
power=Path('tools/power.html').read_text().replace('@@HOME@@',embed(rows('power-distribution'))).replace('@@PLANT@@',embed(rows('power-vn')))
assert '@@' not in power
(out/'power.html').write_text(power)
grants=[]
grant_rows=[r for r in rows('broadband-projects') if r['snapshot']=='2026-12-01']
for r in sorted(grant_rows,key=lambda r:(r['planned_end'],r['project'])):
    grants.append(dict(id=r['project'],name=r['title'],regions=r['nuts3'].split('; '),
        end=r['planned_end'],act=r['legal_act'],eu=int(D(r['eu'])*100),eligible=int(D(r['eligible'])*100),
        rows='–'.join(dict.fromkeys([r['first_row'],r['last_row']]))))
grants_page=Path('tools/grants.html').read_text().replace('@@PROJECTS@@',embed(grants))
(out/'grants.html').write_text(grants_page)
schedules=[[r['origin'],int(r['direction']=='home'),r['weekdays'],r['line'],minutes(r['depart']),minutes(r['arrive'])] for r in rows('pid-direct')]
clinic=Path('tools/clinic.html').read_text().replace('@@PID@@',links['CZPOD']).replace('@@TIM@@',links['CZTIM'])
clinic=clinic.replace('@@DATA@@',embed(schedules)).replace('@@ORIGINS@@',embed([r['origin'] for r in rows('pid-origins')]))
assert '@@' not in clinic
(out/'clinic.html').write_text(clinic)
print('Prepared',len(pages),'pages. Total example:',sum(totals))
if '--html-only' in sys.argv: sys.exit()
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which("chromium"))
    p=browser.new_page()
    p.route('https://**/*',lambda route:route.abort())
    p.set_content(doc)
    p.emulate_media(media='print')
    p.evaluate('document.fonts.ready')
    free=p.evaluate('''() => [...document.querySelectorAll("article")].map(s=>[s.id,Math.round(s.querySelector(".foot").getBoundingClientRect().top-s.querySelector(".copy").getBoundingClientRect().bottom)])''')
    print('Minimum footer clearance',min(free,key=lambda pair:pair[1]))
    assert all(x>8 for key,x in free),[(key,x) for key,x in free if x<=8]
    # Relative file links are dropped when Chromium prints from an in-memory document.
    # Preserve the handbook's internal anchors and give downloadable briefs public addresses.
    from briefs import root
    p.evaluate("""root => document.querySelectorAll('a[href$=".pdf"]').forEach(a=>{
        a.href=new URL(a.getAttribute('href'), root).href
    })""", root)
    dest=Path('output/pdf/handbook.pdf')
    dest.parent.mkdir(parents=True,exist_ok=True)
    p.pdf(path=dest,prefer_css_page_size=True,print_background=True,tagged=True,outline=True)
    shutil.copy(dest,out/dest.name)
    from briefs import render as render_briefs
    render_briefs(browser,doc,style,out,version)
    p.emulate_media(media='screen')
    for w in [320,380,768,1280]:
        p.set_viewport_size(dict(width=w,height=880))
        assert p.evaluate("[...document.querySelectorAll('.outline b')].every(e=>e.offsetHeight<1.6*parseFloat(getComputedStyle(e).fontSize))")
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert p.evaluate("""[...document.querySelectorAll('a[href^="#"]')].every(a=>document.getElementById(a.hash.slice(1)))""")
        for exercise in ['s00c06f1o','s00e06f1o','s00c03d1n','s00e03d1n','s00c10l1o','s00e10l1o','s00c08p1i','s00e08p1i']:
            assert p.evaluate("""id => {
                const s=document.getElementById(id);
                const box=s.querySelector('.scroll');
                const [label,details]=s.querySelectorAll('tbody tr:first-child td');
                const ratio=(id.endsWith('10l1o') || id.endsWith('03d1n') || id.endsWith('06f1o')) ? .56 : 1/3;
                return label.clientWidth < details.clientWidth*ratio && box.scrollWidth<=box.clientWidth+1;
            }""",exercise), (exercise,w)
        assert p.evaluate("""() => [...document.querySelectorAll('article[id*="10l1"] .scroll')].every(box=>box.scrollWidth<=box.clientWidth+1)""")
        if w==380:p.screenshot(path='output/mobile.png')
    import itertools
    road_data=rows('road-burden')
    for start,finish in itertools.combinations_with_replacement(range(2019,2026),2):
        p.select_option('#start-year',str(start))
        p.select_option('#end-year',str(finish))
        for i,(c,k) in enumerate([('CZE','yearbook'),('NLD','national'),('NLD','CARE'),('SGP','police')]):
            selected=[r for r in road_data if r['country']==c and r['series']==k and start<=int(r['year'])<=finish]
            n=sum(int(r['deaths']) for r in selected)
            pop=sum(int(r['population']) for r in selected)
            assert p.locator('#periods tbody tr').nth(i).locator('td').all_text_contents()[1:]==[f(n,0),f(pop,0),f(D(n)*10**6/pop,1)]
    p.select_option('#end-year','2020')
    assert p.input_value('#start-year')=='2020'
    p.click('#recent')
    assert '5.8 above' in p.inner_text('#period-result')
    for w in [380,1120]:
        p.set_viewport_size(dict(width=w,height=2000))
        p.evaluate("document.getElementById('s09y1').scrollIntoView()")
        assert p.evaluate("document.querySelector('#periods').offsetWidth<=document.querySelector('#periods').parentElement.clientWidth")
        assert p.evaluate("document.querySelector('#s09y1 .running').getBoundingClientRect().top>52")
        p.locator('#s09y1').screenshot(path=f'output/road-{w}.png')
    print('All 28 date ranges and 112 series comparisons checked.')
    p=browser.new_page()
    p.set_content(model)
    for i,row in enumerate(rows('project-cash')):
        p.select_option('#preset',str(i))
        assert abs(float(p.get_attribute('#live','data-net'))-float(row['annual_net']))<0.006,row
    p.click('#reset')
    for w in [380,768,1180]:
        p.set_viewport_size(dict(width=w,height=880))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/model-{w}.png',full_page=True)
    p.select_option('#region',index=2)
    assert '50,000,000' in p.inner_text('#warnings')
    p.fill('#eligible_m','')
    assert p.is_hidden('#live') and p.is_visible('#empty')
    p.click('#reset')
    assert p.is_visible('#live') and p.inner_text('#warnings')==''
    print('All rental scenarios, limits, input handling and mobile widths checked.')
    p=browser.new_page()
    p.route('https://**/*',lambda route:route.abort())
    p.set_content(clinic)
    tests=[[int(r['day'][-2:])-3,minutes(r['appointment']),60,int(r['max_wait']),
            int(r['arrivals']),int(r['returns']),int(r['pairs'])] for r in rows('pid-sensitivity')]
    assert p.evaluate('cases=>cases.every(([d,t,l,w,a,b,c])=>String(stats(d,t,l,w))===String([a,b,c]))',tests)
    assert '6 / 48'==p.inner_text('#count')
    assert all(t in p.inner_text('#legs') for t in ('09:01','09:44','12:17','13:00'))
    p.click('#bands button:nth-child(3)')
    assert '39 / 48'==p.inner_text('#count') and '239 min' in p.inner_text('#legs')
    p.select_option('#duration','120')
    p.select_option('#origin','Slaný,Kvíc')
    assert 'No direct arrival' in p.inner_text('#legs')
    p.click('#reset')
    for w in [1180,768,380]:
        p.set_viewport_size(dict(width=w,height=880))
        if w==768:p.click('#lang')
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/clinic-{w}.png',full_page=True)
    assert p.evaluate('document.documentElement.lang')=='cs'
    assert '6 / 48'==p.inner_text('#count')
    print('Kladno schedule browser checks including',len(tests),'comparisons passed.')
    p=browser.new_page()
    p.set_content(grants_page)
    options=p.locator('#region option').evaluate_all("aa=>aa.map(a=>a.value)")
    assert len(set(options))==15
    for code in options:
        p.select_option('#region',code)
        group=[r for r in grant_rows if not code or code in r['nuts3']]
        assert p.locator('details').count()==len(group)
        assert int(p.inner_text('#multi'))==sum(';' in r['nuts3'] for r in group)
        assert int(p.get_attribute('#sum','data-cents'))==sum(int(D(r['eu'])*100) for r in group)
    p.select_option('#region','')
    p.fill('#query','Zelezna')
    assert p.locator('details').count()==1 and '0006087' in p.inner_text('.key')
    p.fill('#query','0006013')
    assert '30. 9. 2028' in p.inner_text('time')
    p.fill('#query','no match!')
    assert p.inner_text('#number')=='0'
    p.click('button[type=reset]')
    p.wait_for_function("document.querySelectorAll('details').length===58")
    p.click('summary')
    for w in [380,768,1180]:
        p.set_viewport_size(dict(width=w,height=1050))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/grants-{w}.png')
    print('Grant tool checked for all regions, multi-region shares, searches and narrow layouts.')
    p=browser.new_page()
    p.set_content(finder)
    p.fill('#q','Zlonice')
    assert {'index.html#s09w','index.html#s09wa'}<=set(p.locator('#results a').evaluate_all("aa=>aa.map(a=>a.getAttribute('href'))"))
    for w in [380,1180]:
        p.set_viewport_size(dict(width=w,height=880))
        assert p.evaluate("document.documentElement.scrollWidth <= innerWidth")
        p.screenshot(path=f'output/find-{w}.png')
    p.select_option('#scope','sources')
    p.fill('#q','Vysocina')
    assert p.locator('a[href="index.html#ref-CZVYRT1"]').count()==1
    p.fill('#q','xyz_no_matches')
    assert p.locator('#results a').count()==0
    print('Chapter and reference search checked.')
    from practice import verify as test_practice
    test_practice(browser,practice_doc)
    from check_calculator import verify
    verify(browser,power,rows)
    from science_tables import verify as test_selection
    test_selection(browser.new_page(),selection_page,rows)
    from flood_tables import verify as test_flood
    test_flood(browser.new_page(),flood_page,rows)
    from utility_tables import verify as test_water
    test_water(browser.new_page(),water_page,rows)
    from waste_tables import verify as test_waste
    test_waste(browser.new_page(),waste_page,rows)
    from pay_browser import verify as test_pay
    test_pay(browser.new_page(),pay_page,rows)
    from care_browser import verify as test_care
    test_care(browser.new_page(),care_page,rows)
    from media_browser import verify as test_media
    test_media(browser.new_page(),media_page,rows)
    from plan_browser import verify as test_plan
    test_plan(browser.new_page(),plan_page,rows)
    from homecare_browser import verify as test_homecare
    test_homecare(browser.new_page(),homecare_page,rows)
    from defence_browser import verify as test_defence
    test_defence(browser.new_page(),defence_page,rows)
    from housing_browser import verify as test_housing
    test_housing(browser.new_page(),housing_page,rows)
    from school_browser import verify as test_schools
    test_schools(browser.new_page(),schools_page,rows)
    offer.check(browser,out)
    division.check(browser,out)
    bonus.check(browser,out)
    deadline.check(browser,out)
    dissent.check(browser,out)
    land.check(browser,out)
    succession.check(browser,out)
    heads.check(browser,out)
    bids.check(browser,out)
    orders.check(browser,out)
    friday.check(browser,out)
    letters.check(browser,out)
    witness.check(browser,out)
    journey.check(browser,out)
    course.check(browser,out)
    browser.close()
from zipfile import ZipFile, ZIP_DEFLATED
# Resolve the site contents only after data.zip is written, including on the first build.
for name,files in [('site/data.zip',list(out.glob('evidence/*'))+list(out.glob('research/*.md'))+list(out.glob('research/defence/*'))+list(out.glob('research/longcare/*'))+list(out.glob('research/sequence/*'))+list(out.glob('research/officials/*'))+list(out.glob('research/causes/*'))+list(out.glob('research/leadership/*'))+list(out.glob('research/permit-decisions/*'))+list(out.glob('research/labs/*'))+list(out.glob('research/tax-amendment/*'))+list(out.glob('research/clinical-return/*'))+list(out.glob('research/appeals/*'))+list(out.glob('research/dissent/*'))+list(out.glob('research/course-work/*'))+list(out.glob('research/rotation/*'))+list(out.glob('research/ward/*'))+list(out.glob('research/land/*'))+list(out.glob('research/succession/*'))+list(out.glob('research/heads/*'))+list(out.glob('research/procurement/*'))+list(out.glob('research/orders/*'))+list(out.glob('research/reentry/*'))+list(out.glob('research/desks/*'))),('output/github-pages.zip',out.rglob('*'))]:
    with ZipFile(name,'w',compression=ZIP_DEFLATED) as z:
        for file in files:
            if file.is_file():z.write(file,file.relative_to(out))
