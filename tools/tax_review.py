"""Transcribe matching single-worker rows from the 2026 EC reports. See research/taxes."""
from pathlib import Path
from decimal import Decimal as D
import hashlib,csv,subprocess,re,json

folder=Path('research/taxes')
cache=Path('.cache')
def output(file,head,rows):
    with (folder/(file+'.csv')).open('w') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(head.split())
        writer.writerows(rows)

def register():
    sources={
        'RVRPT':'Commission 2026 Czechia pp.45–46, Table A3.1, note 57',
        'TXNLEN':'Commission 2026 Netherlands p.37 Table A3.1 and EUROMOD methodology',
        'TXNERV':'NERV working proposals, p.11, relief for low wages and offsets',
        'TXIDEA':'Kalíšková and Šoltés, IDEA 4/2022, summary p.1',
        'TXPAQD':'Vilím et al., PAQ Research, Nov 2024, p.7 and schedule of scenarios',
        'RVPAQL':'PAQ Research, 19 May 2025, quintiles and methods appendix',
        'TXSG':'Singapore MOM, Workfare Income Supplement vs Skills Support',
        'TXSGC':'Singapore GovBenefits, Workfare Income Supplement, 8 July 2026'}
    out=[]
    for k,loc in sources.items():
        meta=json.loads((cache/(k+'.meta')).read_text())
        assert hashlib.sha256((cache/k).read_bytes()).hexdigest()==meta['sha256']
        out.append([k,loc,meta['url'],meta['date'],meta['sha256']])
    manifest=folder/'reviewed.csv'
    if manifest.exists():
        with manifest.open() as stream:
            assert list(csv.reader(stream))[1:]==out,'Input vintage changed. Review before replacing.'
    else:
        output('reviewed','key locator url retrieved sha256',out)

def compare():
    years=[2019,2022,2023,2024,2025]
    wedge={}
    for code,key,n in [('CZ','RVRPT',47),('NL','TXNLEN',38)]:
        page=subprocess.check_output(['pdftotext','-layout','-f',str(n),'-l',str(n),cache/key,'-']).decode()
        assert 'Table A3.1' in page
        assert ' '.join(map(str,years*2)) in ' '.join(page.split())
        for pct in [50,100]:
            line,=[r for r in page.splitlines() if f'Tax wedge at {pct}% of average wage (single person)' in r]
            fields=list(map(D,re.findall(r'\b\d+\.\d+\b',line)))
            assert len(fields)==10
            for i,year in enumerate(years):
                label=(year,pct)
                assert fields[i+5]==wedge.setdefault(label,{'EU':fields[i+5]})['EU']
                wedge[label][code]=fields[i]
    out=[]
    for (year,pct),v in sorted(wedge.items()):
        out.append([year,pct,v['CZ'],v['NL'],v['EU'],v['CZ']-v['NL'],v['CZ']-v['EU']])
    assert out[-2][-2:]==[D('11.5'),D('6.1')]
    assert out[-1][-2:]==[D('2.8'),D('1.4')]
    output('wedge','year percent_own_average cz_pct nl_pct eu27_simple_pct cz_minus_nl_pp cz_minus_eu_pp',out)
    return out

if __name__=='__main__':
    register()
    print('Matched both copies of the EU series and both countries at',len(compare()),'year and pay-level combinations.')
