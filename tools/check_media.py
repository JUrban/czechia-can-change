"""Independent cash, appropriation, index reset, reserve and scope checks."""
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path
import csv, subprocess, zipfile
from lxml import etree

def validate(read,raw=False):
    def data(key):return read("media-"+key)
    state=data("state")
    assert len(state)==14
    assert sum(int(x["czk"]) for x in state if x['type']=='heading' and x['chapter']=='334')==19286771754
    assert [int(r["czk"]) for r in state if r["expenditure_2027"] in ("foreign_radio","media_contributions","government_reserve")]==[26250000,0,8000000000]
    amounts={r["provider"]+'_'+r["year"]+'_'+r["status"]+'_'+r["measure"]:int(r["czk"]) for r in data("funding")}
    assert len(amounts)==18
    assert amounts["CRo_2025_actual_fee_revenue"]-amounts["CRo_2025_actual_fee_receipts"]==55254816
    assert amounts["CT_2027_plan_fee_receipts"]-amounts["CT_2027_bill_contribution"]==1308174000
    assert amounts["CRo_2027_plan_fee_revenue"]-amounts["CRo_2027_bill_contribution"]==457234000
    with open("research/media/as-drafted.csv") as f:
        instalments=list(csv.DictReader(f))
        assert len(instalments)==12 and sum(int(x['combined_czk']) for x in instalments)==7807592000
        assert int(instalments[-1]['radio_czk'])==172147163
    assert not any(row["filing"]=="2461" for row in read("budget-amendments"))
    switches=data("switch")
    assert len(switches)==len(set((r["first_month_or_13"],r["tv_avoided_pct"]) for r in switches))==39
    for row in switches:
        m,n,t,r,s,dt,dr,a,p,g,h,c=map(int,row.values())
        assert m+n==13 and 0<=n<=12 and p in (0,50,100)
        assert s==t+r and s*12-7807592000*n in range(12)
        assert t==478485500*n and dt==(478485500 if n else 0)
        assert r==172147167*max(0,n-1)+dr and dr==(172147167-n//3 if n else 0)
        assert 0<=1200*a-109073000*n*p<1200
        assert (g+a+t)*12==7050000000*n and (h+r)*12==2523000000*n and c==205*n
    rows=data("index")
    assert len(rows)==324
    for rate in [-100,0,200,250,251,500,1000,1001,1250]:
        for option in ['sum_lag1','chain_lag1','chain_lag2','annual_cap']:
            subset=[r for r in rows if int(r["rate_bp"])==rate and r["variant"]==option]
            assert [int(r["grant_year"]) for r in subset]==list(range(2028,2037))
            prior=rate if option.endswith("lag1") else 0
            price=D(1)+D(prior)/10000
            running=prior
            begin=2026
            tv,radio=D(5741826000),D(2065766000)
            for x in subset:
                y,start,end,change,t,r,total=map(int,list(x.values())[2:])
                assert end==y-1-int(option=="chain_lag2")
                price*=D(1)+D(rate)/10000
                running+=rate
                if option=="annual_cap":
                    assert start==end and change==min(1000,max(0,rate))
                else:
                    assert start==begin
                    trigger=running>1000 if option=="sum_lag1" else price>D("1.10")
                    assert change==1000*trigger,(x,price,running)
                if change:
                    price,running,begin=D(1),0,end+1
                tv,radio=[(v*(1+D(change)/10000)).to_integral_value(rounding=ROUND_CEILING) for v in (tv,radio)]
                assert (tv,radio,tv+radio)==(t,r,total)
    nl=data("dutch")
    assert len(nl)==7 and [r["stage"] for r in nl[:3]]==["actual","budget","draft"]
    assert int(nl[1]['national_k'])-int(nl[2]['national_k'])==114215
    rev={k:list(map(int,v)) for k,*v in (r.values() for r in data("revision"))}
    for a,d,b in rev.values():assert a+d==b
    for i in range(3):
        assert rev["available"][i]==rev["ministry"][i]+rev["advertising"][i]==rev["reserve_net"][i]+rev["outlays"][i]
    assert int(nl[2]["spending_k"])==rev["available"][0]==1220394
    assert rev["reserve_net"]==[11850,-47700,-35850]
    opening,base,ad,events,costs,closing=[int(r["eur_k"]) for r in data("reserve")]
    assert opening+base+ad+events+costs==closing==221452
    assert base+ad+events==rev["reserve_net"][-1]
    n,co,g,a,rights,som,r,org,reg=[int(row["eur_k"]) for row in data("remit")]
    assert n==co+rights+som==939065 and rights==-events and co==g+a
    assert int(nl[2]["national_k"])+int(nl[2]["cobo_k"])==co
    assert r==org+reg==int(nl[2]["regional_k"])==200983
    areas=data("areas")
    assert len(areas)==len({r["area"] for r in areas})==80
    assert sum(int(r["printed_eur"]) for r in areas)==31900000-4
    assert sum(int(r["printed_share_bp"]) for r in areas)==10000
    names=set()
    for r in areas:
        towns=r["municipalities"].split(" / ")
        assert len(towns)==int(r["members"])
        names.update(towns)
        assert int(r["equal_component_eur"])==159500==int(r["printed_eur"])-int(r["balance_eur"])
    assert len(names)==sum(int(x["members"]) for x in areas)==342
    assert "Nuenen, Gerwen en Nederwetten" in names
    relief=data("relief")
    assert len(relief)==60
    for row in relief:
        a,b,p,m,h,t,r,s=map(int,row.values())
        assert a==450000 and b in (150000,170000) and (a+b)*p==100*h
        assert t==150*m*h and r==55*m*h and s==t+r
    assert max(int(row["total_czk"]) for row in relief)==1525200000
    if raw:
        table=" ".join(Path(".cache/MEDL39959.txt").read_text().split())
        for row in areas:
            share=int(row["printed_share_bp"])
            assert (row["area"]+" "+str(share//100)+","+f"{share%100:02d}% € "+format(int(row["printed_eur"]),",d").replace(",",".")) in table
        assert "Totaal 100% € 31.900.000" in table
        for key,p,targets in [
            ("ME231",1,["5 741 826 000","10 procentních bodů"]),
            ("ME231",2,["2 065 766 000","10 procentních bodů"]),
            ("ME2312",34,["4,96 %","1 771 561 000"]),
            ("METVB",5,["7 050 000","7 206 000"]),("METVB",20,["141 671","32 598","109 073"]),
            ("MERA27",13,["2 476 200","2 451 000","2 523 000","80 700","26 250"]),
            ("MERAD25",193,["2 260 925 184","2 070 933"]),("MERAD25",301,["2 316 180","2 065 766"]),
            ("MECZEXP3",69,["174,2 mld.", "8 mld."]),("CZPACKD",43,["2461","8 750 000"]),("MESGQ",9,["79.8","77.9","78.5","75.0"])]:
            s=" ".join(subprocess.check_output(["pdftotext","-f",str(p),"-l",str(p),".cache/"+key,"-"],stderr=subprocess.DEVNULL).decode().split())
            for target in targets:assert target in s,(key,p,target)
        doc=etree.fromstring(zipfile.ZipFile(".cache/MENLDO").read("word/document.xml"))
        cells=["".join(t.itertext()).strip() for t in doc.iterfind(".//{*}tc")]
        for table in ["revision","reserve","remit"]:
            for row in data(table):
                for v in list(row.values())[1:]:
                    if int(v):assert f"{int(v):,}".replace(",",".") in cells,v
        assert "election" in Path(".cache/MEEUXB.txt").read_text() and "sustainable and predictable financial resources" in Path(".cache/MEEUXB.txt").read_text()
    print("Czech media fees, 39 transitions, 324 price tests and Dutch reserve reconciliation checked.")
