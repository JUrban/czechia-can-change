"""Independent checks for defence budgeting, advances and conditional scenarios."""
from decimal import Decimal as D
from pathlib import Path
import math, re, subprocess, zipfile
from lxml import etree

def validate(read, raw=False):
    data = lambda key: read("defence-"+key)
    enacted = data("enacted")
    assert len({r["chapter"] for r in enacted})==len(enacted)==48
    voted = {r["chapter"]:int(r["defence_indicator_2027_czk"]) for r in enacted}
    assert sum(voted.values())==194600996057 and sum(bool(n) for n in voted.values())==11
    p = data("proposal")
    assert p[9]["chapter"]=="333" and p[9]["sr_2025_czk"]==""
    for r in p[:17]:
        assert voted[r['chapter']]-int(r['sr_2027_czk'])==(35148462 if r['chapter']=='307' else 0)
    for k in ("sr_2025_czk","sk_2025_czk","sr_2026_czk","sr_2027_czk"):
        assert sum(int(r[k] or 0) for r in p[:17]) == int(p[17][k])+int(k=="sk_2025_czk")
        assert int(p[17][k])+int(p[18][k])==int(p[19][k])
    related = data("related")
    assert len(related)==11 and int(related[-1]["estimate_2027_czk"])==17000000000
    total = sum(int(r["estimate_2027_czk"]) for r in related)
    assert total==180036608492
    gdp = int(p[-1]["sr_2027_czk"])
    assert gdp==9537400000000
    net = int(p[17]["sr_2027_czk"])
    assert net+total==374602456087 and net+min(total,gdp*3//200)==337626847595
    assert net-gdp//50==3817847595 and net-int(p[17]["sr_2026_czk"])==9934255136
    stock = data("stock")
    assert len(stock)==5
    for i,r in enumerate(stock):
        yr,c,s,l,t,key,page,annex = r.values()
        assert int(yr)==2021+i and key.endswith(yr[2:])
        assert D(c)+D(s)+D(l)==D(t)
    assert D(t)-D(stock[-2]["total_czk"])==D("40799151477.63")
    stages = data("age")
    assert len(stages)==48
    totals = {}
    for account in "XK":
        for yr in range(2022,2026):
            rows=[r for r in stages if r["account"]==account and int(r["year"])==yr]
            assert len(rows)==6 and rows[-1]["printed_origin"]=="Totaal"
            vals=[[int(n or 0) for n in list(r.values())[4:]] for r in rows]
            assert all(a+b==c+d for a,b,c,d in vals)
            diff = [sum(c[:-1])-c[-1] for c in zip(*vals)]
            assert diff==([0,0,1,-1] if account=="K" and yr==2024 else [0]*4)
            assert rows[0]['printed_origin']==(f"≤{yr-4}" if yr<2025 else "<2021")
            if yr>2022:
                assert vals[-1][0]==prev[-1][-1]
                for a,b in zip(vals[1:4],prev[2:5]):assert a[0]==b[-1]
                assert abs(vals[0][0]-prev[0][-1]-prev[1][-1])<=1
            prev=vals
            totals[yr,account]=vals[-1][-1]
    for r in data("scope"):
        y,x,k,v,pens,q=map(int,r.values())
        assert x==totals[y,"X"] and k==totals[y,"K"] and x+k==v==pens+q
        assert round(q/1e6,1)=={2024:6.1,2025:12.0}[y]
    nl = data("dutch")
    assert len(nl)==5
    for r in nl:
        year,base,u,other,reserve,pension,combined,pct,excl,pct2,d,e = map(D,r.values())
        assert base+u+other+reserve+pension-combined==d and combined-u==excl
        assert abs(d)<=1 and abs(e)<=1
    assert [(r["czechia_pct_2021_prices"],r["netherlands_pct_2021_prices"]) for r in data("nato")]==[("1.99","2.02"),("1.86","2.53"),("2.01","2.58")]
    sg = data("singapore")
    for a,b,c in list(zip(*(r.values() for r in sg)))[1:]:assert int(a)+int(b)==int(c)
    assert int(sg[-1]["estimated_fy26_sgd"])==24933880000
    tests = data("terms")
    assert len(tests)==len({tuple(r.values())[:6] for r in tests})==720
    for r in tests:
        price,contract,advance,fee,rate,months,cost,delta = map(float,r.values())
        g = math.exp(months/12*math.log1p(rate/10000))
        assert abs((advance+fee)*g-advance-cost)<.00501
        # Independently express the difference at time zero.
        assert abs((price-contract+advance)/g-advance-fee-delta/g)<.00501
    # Compare both printed examples with the financing model, including the final settlement.
    cases = {int(r['months']): r for r in tests if tuple(map(int,list(r.values())[:5]))==(100000000,96000000,40000000,200000,490)}
    for lang in 'ce':
        paper = Path(f'manuscript/00{lang}10s1d.md').read_text()
        balances = Path(f'manuscript/00{lang}10s1c.md').read_text()
        def local(v):
            return v.replace(',', ' ').replace('.', ',') if lang=='c' else v
        for months in (12,18,24,36):
            r=cases[months]
            cost,delta=map(D,list(r.values())[-2:])
            row=next(l for l in paper.splitlines() if l.startswith(f'|Za {months} ' if lang=='c' else f'|{months} '))
            assert local(f'{cost:,.0f}') in row and local(f'{delta:+,.0f}').replace('-','−') in row
            if months==24:
                funded=D(r['advance_czk'])+cost
                total=D(r['contract_price_czk'])+cost
                for n in (funded,total):
                    assert local(f'{n/1000000:.3f}') in paper
        for r in stock:
            assert local(f'|{r["year"]}|{D(r["total_czk"])/1000000000:.2f}|') in balances
    assert len(data("review"))==9
    for r in data("review"):
        rate,start,count,unit,end,hours,cost=map(int,list(r.values())[1:])
        assert start+count*unit+end==hours and rate*hours==cost
    if raw:
        for r in stock:
            pg=r["pdf_page"]
            body=subprocess.check_output(["pdftotext","-f",pg,"-l",pg,".cache/"+r["source"],"-"],stderr=subprocess.DEVNULL).decode()
            digits=re.sub(r"\D","",body)
            for x in list(r.values())[1:5]:assert x.replace(".","") in digits,x
        xml=etree.fromstring(zipfile.ZipFile(".cache/DECH69A").read("word/document.xml"))
        assert "190856884624" in re.sub(r"\D","","".join(xml.itertext()))
        for key,needle in [("DESEC","poslanci a senátoři Parlamentu"),("DEE26","spring 2027"),
                           ("DEFL","Zálohy musí být vyúčtovány v termínu stanoveném ministerstvem"),
                           ("DENLR","onzeker aan. Dit bedraagt in totaal € 304,2 miljoen"),
                           ("DEFC","u kterých se podle § 14 odst. 3"),("DECH45A","155 952 215,73"),
                           ("DEFCB","nejpozději v dubnu běžného roku"),("DESGR","fixed schedules of rates")]:
            assert needle in " ".join(Path(".cache/"+key+".txt").read_text().split()),key
    print("Defence checks passed for 48 voted chapters, five Czech balances, eight Dutch tables, Head J and 720 advance tests.")
