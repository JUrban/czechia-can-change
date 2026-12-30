"""Housing supply. Build aggregate exhibits from the frozen source manifest."""
from pathlib import Path
from collections import defaultdict, Counter
import csv, json, re, math
from decimal import Decimal as D
from openpyxl import load_workbook
from homes_first import scenarios, dutch

DEST=Path("evidence")

def save(name,fields,rows):
    with (DEST/("housing-"+name+".csv")).open("w") as stream:
        w=csv.writer(stream,lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)

def czech():
    totals={}
    costs=defaultdict(list)
    rows=[]
    for src in ("CZHBASIC","HREG"):
        national=src=="CZHBASIC"
        with open(".cache/"+src,"rb") as f:
            wb=load_workbook(f,data_only=True,read_only=True)
            for sheet in wb.worksheets[:1 if national else 14]:
                year=0
                place="Česko" if national else sheet.title
                for n,t in enumerate(sheet.values,1):
                    if str(t[0])[:4].isnumeric():year=int(str(t[0])[:4])
                    if t[1]!="Bytové domy" or year<2010:continue
                    b,u=t[2:4]
                    a,useful,c,per,area=t[13:18] if national else t[5:10]
                    if year==2025:
                        assert useful=="." and (not national or t[11]==t[12]==".")
                        useful=None
                    if c=="i.d.":
                        assert per==area=="i.d."
                        c=per=area=None
                    else:
                        assert math.isclose(c/u/1000,per) and math.isclose(c/a,area)
                    mo=t[11] if national and year<2025 else None
                    if mo:assert math.isclose(t[12],mo/b)
                    rec=(b,u,a,useful,c)
                    if national:totals[year]=rec
                    else:costs[year].append(rec)
                    rows.append((year,place,b,u,a,useful,c,round(per,6) if per else None,round(area,6) if area else None,
                                 mo,src,sheet.title,n))
    for y,vals in costs.items():
        assert len(vals)==14
        for expected,col in zip(totals[y],zip(*vals)):
            if None not in col:assert sum(col)==expected,(y,col)
    assert len(rows)==240 and len({r[:2] for r in rows})==240
    assert sum(r[6] is None for r in rows)==8
    save("costs","year place buildings dwellings living_m2 useful_m2 investment_thousand_czk million_czk_per_home thousand_czk_per_living_m2 construction_months_sum source sheet row",rows)

def singapore():
    places=defaultdict(Counter)
    vintages=defaultdict(Counter)
    ids=[]
    keys=set()
    for k in "HSGR0 HSGR1 HSGR2 HSGR3 HSGROW2".split():
        d=json.loads(Path(".cache",k).read_text())["result"]
        for x in d["records"]:
            ids.append(x["_id"])
            keys.add((x["blk_no"],x["street"]))
            y=int(x["year_completed"])
            u=int(x["total_dwelling_units"])
            s,r=[sum(int(x[k]) for k in x if k.endswith(suffix)) for suffix in ("_sold","_rental")]
            assert u==r+s and (u>0)==(x["residential"]=="Y")
            rec=dict(records=1,residential_blocks=int(u>0),units=u,sold=s,rental=r,
                     mixed_blocks=int(r>0 and s>0),rental_in_mixed=r if s else 0,
                     rental_only_blocks=int(r>0 and not s))
            places[x["bldg_contract_town"]].update(rec)
            vintages[y].update(rec)
    assert ids==list(range(1,13393)) and len(keys)==len(ids)
    for name,label,data in (("hdb-town","bldg_contract_town",places),("hdb-year","year_completed",vintages)):
        save(name,label+" "+" ".join(rec),[(k,*[group[c] for c in rec]) for k,group in sorted(data.items())])
    print("HDB, 8 Oct 2026 snapshot",sum(vintages.values(),Counter()))
    print("HDB, vintage since 2020",sum((g for y,g in vintages.items() if y>=2020),Counter()))

def brno():
    # Key the report rows by project name. The accounts use a shortened street number.
    units={"Vranovská 365/1":(2318,16,22,2023),"Hálkova 624/4":(2294,None,12,2024),"Křenová 47":(2613,6,12,2023)}
    rows=[]
    cumulative={}
    for year in range(2021,2025):
        src="HACC"+str(year)[-2:]
        for n,t in enumerate(Path(".cache",src+".txt").read_text().split("\f"),1):
            if "čerpání rozpočtu kapitálových výdajů" not in t.lower():continue
            for line in t.splitlines():
                for street,(org,old,new,done) in units.items():
                    if street not in line or not re.search(r"% +BO\s*$",line):continue
                    cells=re.split("  +",line.strip())
                    start,end,budget,prior,approved,amended,actual=[int(x.replace(" ","")) for x in cells[-9:-2]]
                    assert 2017<=start<=year<=end<=done
                    assert round(actual/amended*100,1)==float(cells[-2].strip("%").replace(",","."))
                    assert cumulative.get(org,prior)==prior
                    cumulative[org]=prior+actual
                    rows.append((year,org,street,start,end,budget,prior,approved,amended,actual,prior+actual,
                                 old,new,done,src,n))
    assert cumulative=={2318:74654,2294:45458,2613:35798} and len(rows)==10,(cumulative,len(rows))
    save("brno","year org account_label start_year planned_end project_budget_k prior_actual_k approved_k amended_k annual_actual_k cumulative_k previous_units completed_units completed_year source pdf_page",rows)
    # Prices in the works contract and amendments. Split the two conditional components of no. 3.
    prices={
        2318:[("HVD0",6,"base","51198905.91"),("HVD1",2,"1","53259195.80"),
              ("HVD2",2,"2","55765683.86"),("HVD3B",2,"3A","56663853.08"),
              ("HVD3B",2,"3B","61992512.60"),("HVD4",2,"4","62116028.18")],
        2294:[("HHD0",10,"base","37790000.00"),("HHD1B",2,"1","38008097.00"),
              ("HHD2",2,"2","38262302.77"),("HHD3",2,"3","38349065.26")]}
    changes=[]
    for org,priceset in prices.items():
        prev=None
        for src,page,stage,price in priceset:
            text=Path(".cache",src+".txt").read_text().split("\f")[page-1]
            clean=re.sub(r"[.\s]","",text).replace(",",".")
            assert price in clean,(src,price)
            delta=D(price)-prev if prev else None
            if prev:assert str(delta) in clean,(src,delta)
            changes.append((org,stage,price,delta,src,page))
            prev=D(price)
    save("works","org step price_czk_ex_vat increase_czk_ex_vat source pdf_page",changes)

if __name__=="__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        scenarios(path)
        dutch(path)
        for f,name in (("housing-examples","floor"),("haaglanden","haaglanden")):
            data=(path/(f+".csv")).read_bytes()
            assert data==Path("research/homes",f+".csv").read_bytes()
            (DEST/("housing-"+name+".csv")).write_bytes(data)
    czech()
    singapore()
    brno()
# Same real resource accounting horizon for both strategies. No price data in these scenarios.
def life():
    from itertools import product
    rows=[]
    for r in (0,3,5):
        rate=r/100
        def years(delay):return sum((1+rate)**-y for y in range(delay+1,31))
        for kind in ("repair","build"):
            rehab=kind=="repair"
            unit_count=20
            land=6 if rehab else 10
            works=54 if rehab else 70
            annual=45000 if rehab else 33000
            for delay,occupancy,baseline,overrun,residual in product(
                [1,3] if rehab else [3,5],[95,85],[0,2,4,19] if rehab else [0],[0,20],[6,0] if rehab else [24,0]):
                cap=land+works*(1+overrun/100)
                cost=cap*1e6+annual*unit_count*years(delay)-residual*1e6/(1+rate)**30
                units=unit_count*occupancy/100*years(delay)-baseline*years(0)
                rows.append([kind,r,unit_count,works,land,overrun,delay,occupancy,baseline,annual,residual,
                            round(cost,2),round(units,6),round(cost/units) if units>0 else None])
    save("life","strategy real_rate_pct flats initial_work_m asset_m work_overrun_pct full_years_closed occupancy_pct existing_occupied annual_czk_per_flat residual_year30_m pv_czk pv_extra_occupied_years czk_per_extra_occupied_year",rows)

if __name__=="__main__": life()
