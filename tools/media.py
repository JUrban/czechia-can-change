"""Rebuild the public media tables. Run media_first.py first for the original twelve payments."""
import csv, re
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile
from lxml import etree

def save(name, header, rows):
    with Path("evidence", "media-"+name+".csv").open("w") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)

def pages(key):
    return [" ".join(s.split()) for s in Path(".cache",key+".txt").read_text().split("\f")]

def block(key, page, label, pattern):
    text=pages(key)[page-1]
    matches=re.findall(re.escape(label)+" "+pattern,text)
    assert len(matches)==1, (key, page, label)
    return [int(s.replace(" ",""))*1000 for s in matches[0]]

def two(key,page,label):
    return block(key,page,label,r"(\d \d{3} \d{3}) (\d \d{3} \d{3})")

# Nominal CZK. Cash receipts / accrued fee income / fund release are deliberately separate.
tv27,tv26=two("METVB",5,"Příjem z televizních poplatků")
release=two("METVB",5,"Zúčtování fondu televizních poplatků")[0]
r26,r27=two("MERA27",4,"Výnosy z rozhlasových poplatků")
original,plan=two("MERA27",13,"Výnosy z rozhlasových poplatků")
assert plan==r27
foreign=block("MERA27",4,"Výnosy ze zahraničního vysílání",r"(\d+ \d{3}) (\d+ \d{3})")[1]
radio25,radio24=two("MERAD25",301,"Výnosy – z rozhlasových poplatků")
grants=[int(re.search(r"Příspěvek pro rok 2027 činí celkem ([0-9 ]+) Kč",p)[1].replace(" ","")) for p in pages("ME231")[:2]]
assert grants[1]==radio24
assert "2 260 925 184" in pages("MERAD25")[192]
save("funding","provider year status measure czk source pdf_page_or_section",[
    ("CT",2024,"actual","fee_receipts",grants[0],"MECTF","indicators"),
    ("CT",2025,"actual","fee_receipts",6337872000,"METV25",149),
    ("CT",2026,"plan","fee_receipts",tv26,"METVB2",5),
    ("CT",2027,"plan","fee_receipts",tv27,"METVB",5),
    ("CT",2027,"plan","fee_fund_release",release,"METVB",5),
    ("CT",2027,"plan","collection_cost",141671000,"METVB",20),
    ("CT",2027,"plan","recovery_income",32598000,"METVB",20),
    ("CT",2027,"bill","contribution",grants[0],"ME231",1),
    ("CRo",2024,"actual","fee_revenue",radio24,"MERAD25",301),
    ("CRo",2024,"actual","fee_receipts_rounded",2070933000,"MERAD25",193),
    ("CRo",2025,"actual","fee_revenue",radio25,"MERAD25",301),
    ("CRo",2025,"actual","fee_receipts",2260925184,"MERAD25",193),
    ("CRo",2026,"original_plan","fee_revenue",original,"MERA27",13),
    ("CRo",2026,"revised_plan","fee_revenue",r26,"MERA27",13),
    ("CRo",2027,"plan","fee_revenue",r27,"MERA27",4),
    ("CRo",2027,"plan","collection_commission",80700000,"MERA27",13),
    ("CRo",2027,"plan","foreign_service",foreign,"MERA27",4),
    ("CRo",2027,"bill","contribution",grants[1],"ME231",2)])
# Manual transcription of the scanned Act. Subitems are never summed with parents.
items=[
("research",504181381),("churches",3785050419),("ministry_tasks",520967619),
("organisations",10250999785),("cultural_services",1281389500),
("monuments",820000000),("minorities",40000000),("regional_facilities",170000000),
("audiovisual_fund",1911683050),("culture_fund",2500000),("media_contributions",0)]
assert sum(x[1] for x in items)==19286771754
save("state","source pdf_page chapter type expenditure_2027 czk",[
    ("PWFIN",6,306,"subitem","foreign_radio",26250000),
    ("PWFIN",28,334,"total","culture",19286771754),
    *(("PWFIN",28+(i>=8),334,"heading",key,val) for i,(key,val) in enumerate(items)),
    ("PWFIN",58,398,"heading","government_reserve",8000000000)])
assert foreign==26250000
assert "8 750 000" in pages("CZPACKD")[42] and "2461" in pages("CZPACKD")[42]
# Proposed prospective replacement scenario only. Round the total for the remaining months
# up to the nearest crown per entity, reconcile December. No new fees in those months.
def up(value):
    return -(-value.numerator//value.denominator)
def bridges():
    for start in range(1,14):
        n=13-start
        tv,r=[up(Fraction(n*g,12)) for g in grants]
        regular=[up(Fraction(g,12)) for g in grants]
        last=[g-max(n-1,0)*b for g,b in zip([tv,r],regular)]
        for pct in [0,50,100]:
            avoided=up(Fraction(n*pct*109073000,1200))
            yield [start,n,tv,r,tv+r,*last,avoided,pct,tv27*n//12-tv-avoided,r27*n//12-r,205*n]
save("switch","first_month_or_13 months tv_czk radio_czk state_czk tv_dec_czk radio_dec_czk tv_avoided_czk tv_avoided_pct tv_receipts_gap_after_offset_czk radio_revenue_gap_czk dual_fee_avoided_czk",bridges())
# Constant synthetic inflation in hundredths of a percentage point, assumed from 2026.
# All variants exhaust the comparison window following a trigger. No repeated use of a year.
def scenarios():
    for rate in [-100,0,200,250,251,500,1000,1001,1250]:
        for model in ["sum_lag1","chain_lag1","chain_lag2","annual_cap"]:
            start=2026
            tv,radio=grants
            for y in range(2028,2037):
                end=y-(2 if model=="chain_lag2" else 1)
                span=end-start+1
                if model=="annual_cap":
                    start=end
                    change=max(0,min(1000,rate))
                elif model=="sum_lag1":
                    change=1000 if rate*span>1000 else 0
                else:
                    change=1000 if (10000+rate)**span*10>11*10000**span else 0
                tv,radio=[up(Fraction(x*(10000+change),10000)) for x in (tv,radio)]
                yield [rate,model,y,start,end,change,tv,radio,tv+radio]
                if change:start=end+1
save("index","rate_bp variant grant_year from_year through_year rise_bp tv_czk radio_czk state_czk",scenarios())
# Dutch Article 15. Nominal EUR thousands as printed. Revisions in the separate letter.
lines=Path(".cache/MEUNLB.txt").read_text().split("Tabel 71 Budgettaire gevolgen van beleid art. 15")[1].splitlines()
def annual(label):
    pos=lines.index(label)
    return [int(s.replace(".","")) for s in lines[pos+1:pos+8]]
save("dutch","year stage obligations_k spending_k national_k regional_k music_k cobo_k",
     zip(range(2025,2032),["actual","budget","draft"]+["projection"]*4,
         *(annual(label) for label in ["Verplichtingen","Uitgaven","Landelijke publieke omroep",
            "Regionale Omroep","Stichting Omroep Muziek","Co-productiefonds Binnenlandse Omroep (CoBO)"])))
w="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
with ZipFile('.cache/MENLDO') as f:
    document=etree.fromstring(f.read('word/document.xml'))
def parse(tr):
    return ["".join(el.text or "" for el in cell.iter(w+"t")).strip() for cell in tr.iter(w+"tc")]
rows=[parse(tr) for tr in document.iter(w+"tr")]
def line(fragment,occurrence=0):
    cells=[r for r in rows if fragment in r[0]][occurrence]
    return [int(s.replace(".","").replace("−","-")) for s in cells[1:]]
def update():
    for key,label in [("available","Totaal beschikbaar budget"),("reserve_net","de post dotatie"),("outlays","waarvan uitgavenbudget")]:
        yield [key,*line(label,2 if key=="available" else 0)]
    for key,label in [("ministry","waarvan OCW-middelen"),("advertising","waarvan Ster-inkomsten")]:
        a,b=[line(label,i)[0] for i in [0,1]]
        yield [key,a,b-a,b]
save("revision","budget_component draft_eur_k change_eur_k revised_eur_k",update())
save("reserve","component eur_k",[(key,line(label)[0]) for key,label in [
    ("opening","liquide middelen AMr ultimo 2026"),("planned","AMr 2027 conform"),
    ("ad_revision","Actualisatie Ster-raming 2027"),("rights","financiering superevenementen"),
    ("advances","bevoorschotting frictiekosten"),("closing","liquide middelen AMr ultimo 2027")]])
save("remit","component eur_k",[(key,line(label,i)[0]) for key,label,i in [
    ("national_package","Totaal beschikbaar budget",3),("national_with_cobo","inclusief CoBO",0),
    ("state_share","aandeel rijksmediabijdrage",0),("advertising_share","aandeel reclame",0),
    ("rights","financiering superevenementen",1),("music","Stichting Omroep Muziek",0),
    ("regional_package","Totaal beschikbaar budget",4),("rpo","voor St. RPO",0),
    ("regions","voor regionale publieke omroepen",0)]])
print("CZ funding, budget, 39 switches, 324 index cases and Dutch letter extracted.")
# Join the two published service-area annexes. The comma in GM0820 is part of the name.
from lxml import html
import json
def area_table(key):
    table=html.fromstring(Path(".cache",key).read_bytes().decode()).xpath("//table")[-1]
    return [[" ".join(cell.text_content().split()) for cell in row.xpath("./td")] for row in table.xpath(".//tr")[1:]]
places=area_table("MEDL355")
shares=area_table("MEDL39959")
title=next(r["Title"] for r in json.loads(Path(".cache/MADNC").read_text())["value"] if r["Identifier"]=="GM0820")
assert title=="Nuenen, Gerwen en Nederwetten"
assert shares[-1]==["Totaal","100%","€ 31.900.000"]
funds={name:(int(share[:-1].replace(",","")),int(val[2:].replace(".",""))) for name,share,val in shares[:-1]}
assert len(places)==len(funds)==80 and set(funds)=={n for n,_ in places}
def local():
    for name,members in places:
        towns=[s.replace("@",title) for s in members.replace(title,"@").split(", ")]
        bp,amount=funds[name]
        equal=31900000*40//100//80
        yield [name,len(towns)," / ".join(towns),bp,amount,equal,amount-equal]
save("areas","area members municipalities printed_share_bp printed_eur equal_component_eur balance_eur",local())
print("Local service-area ratio and total",max(x[4] for x in local())/min(x[4] for x in local()),sum(x[4] for x in local()))
# Sponsors' rounded household counts. Effective share combines current payment of both
# fees and exit, with no younger successor. Constant rates and no other exemptions priced.
src=pages("ME201")[5]
assert "450 tisíc seniorů" in src and "150 000 až 170 000 párů" in src
save("relief","single_households pair_households effective_pct months dual_households tv_czk radio_czk total_czk",
     ([450000,pairs,pct,m,h,h*m*150,h*m*55,h*m*205] for pairs in (150000,170000)
      for pct in (0,10,25,50,75,100) for m in (1,3,6,9,12) for h in [(450000+pairs)*pct//100]))
