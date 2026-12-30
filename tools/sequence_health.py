"""Independent year and liquidity checks for print 280. Run from repository root."""
import csv,sys,re
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string as idx

dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path('research/sequence')
dest.mkdir(parents=True,exist_ok=True)
def save(name,head,rows):
    with (dest/(name+'.csv')).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([head.split(),*rows])
def fmt(n,places=3):return D(str(n)).quantize(D(1).scaleb(-places),rounding=ROUND_HALF_UP)
def page(k,n):
    return ' '.join(Path('.cache',k+'.txt').read_text().split('\f')[n-1].split())
def number(d,digits):
    return f'{fmt(d,digits):,}'.replace(',',' ').replace('.',',')
with open('.cache/SEHPB','rb') as f:
    book=load_workbook(f,data_only=True,read_only=True)
    spec=[list(book.worksheets[i].values) for i in [0,2,4]]
def cell(sheet,row,col):
    return spec[sheet][row-1][idx(col)-1]
def values(sheet,row,cols):
    return [D(str(cell(sheet,row,c))) for c in cols.split()]

# Published differences and indices are values, not expressions. Test candidate base years.
fields='income redistributed_premiums redistribution_component other_income supplementary_income overseas_payments expenditure health_services overhead foreigners supplementary_cost balance core_balance'.split()
rows=[]
pdf=page('SEHPBP',11)
assert '2025 2025 - 2024 2025/2024' in pdf
assert '2025' in str(cell(2,6,'BN')) and '2024' in str(cell(2,6,'BN'))
for n,k in zip([*range(7,13),*range(14,21)],fields,strict=True):
    a,b,c,d,e,g,h,j=values(2,n,'BG BJ BM BN BO BP BQ BR')
    assert all(abs(v)<D('0.000001') for v in (c-a-d,100*c/a-e,g-c-h,100*g/c-j))
    assert abs(c-b-d)>1 and abs(100*c/b-e)>D('.01')
    # Independently check the table printed in the PDF, in millions at displayed precision.
    shown=' '.join(number(t,q) for t,q in [(c,0),(d,0),(e,1),(g,0),(h,0),(j,1)])
    assert shown in pdf,(n,shown)
    rows.append([n,k,*[fmt(x,6) for x in (a,b,c,d,c-b,e,100*c/b,g,h,j)]])
save('base-years','row series actual_2023 actual_2024 expected_2025 printed_difference difference_vs_2024 printed_index index_vs_2024 plan_2026 difference_vs_2025 index_vs_2025',rows)

# Read the same amount horizontally in table 1 and vertically in 1b where comparable.
fund=[]
for yr,cols,offset in [(2025,'D W AM AS AA AI AY',0),(2026,'E X AN AT AB AJ AZ',15)]:
    for r,col in zip([*range(7,14),15],'BCDEFGHK',strict=True):
        ident=cell(0,r,'A') if r!=15 else 'all'
        population,income,spend,net,clinical,health,late=values(0,r,cols)
        assert abs(income-spend-net)<D('.001')
        base,bank,days,due,open_bill=[values(1,n+offset,col)[0] for n in (3,7,8,10,12)]
        assert abs(clinical-base)<D('.001') and late==due
        assert abs(days-bank*365/base)<D('.00001')
        fund.append([yr,ident,*map(lambda v:fmt(v,4),[population,income,spend,net,base,health,bank,days,open_bill,late])])
    for i in [2,3,4,5,6,7,8,10,11]:
        assert abs(sum(v[i] for v in fund[-8:-1])-fund[-1][i])<D('.001')
    for s,i in zip([7,14,19,15],[3,4,5,7]):
        assert abs(values(2,s,'BM' if yr==2025 else 'BP')[0]*1000-fund[-1][i])<D('.001')
save('insurers','year insurer mean_insured income expense balance basic_fund_care all_fund_care basic_bank basic_days providers_not_due providers_past_due',fund)

# The 2025 report gives two separate columns for the original plan and the eventual outcome.
bank=[[2025,'plan',10418755,313669770,321149719,2938806],
      [2025,'outturn',11121295,314524355,316441656,9203994]]
for _,_,a,b,c,d in bank:
    assert a+b-c==d
    assert all(number(x,0) in page('SEVR',81) for x in [a,b,c]) and number(d,0) in page('SEVR',82)
save('vzp-bank','year status opening income spending closing',bank)

# SEVP2 is a November 2025 outlook. Keep accounts excluding other activity distinct.
outlook=[[2026,328660180,338389742,-9729562,18685364,914120,41960000,38134000],
         [2027,342456780,353803352,-11346572,7338792,100000,43820000,39628000],
         [2028,356553380,363490235,-6936855,401937,100000,52403000,41203000]]
for i,(y,a,b,c,d,e,g,h) in enumerate(outlook):
    assert a-b==c and all(number(v,0) in page('SEVP2',3) for v in [a,b,c,d,e,g,h])
    if i:assert outlook[i-1][4]+c==d
save('vzp-outlook','year income spending balance all_bank basic_bank liabilities receivables',outlook)
print('Print 280 verified for 13 row comparisons, seven insurers, two aggregate years and three VZP outlook years.')
print('Cash and cash less the change in late provider liabilities, CZK thousand:',fund[-1][5],fund[-1][5]-fund[-1][-1]+fund[7][-1])
