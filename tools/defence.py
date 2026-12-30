"""Reproduce the public defence tables. Keep the two scanned transcriptions as inputs."""
import csv, hashlib, re, subprocess, sys
from pathlib import Path
from decimal import Decimal as D, ROUND_HALF_UP
from itertools import product
from lxml import html

root = Path("research/defence")
out = Path("evidence")
raw = Path(".cache")
money = lambda n: D(n).quantize(D("0.01"), rounding=ROUND_HALF_UP)

def save(name, header, rows):
    with (out/("defence-"+name+".csv")).open("w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)

def czech():
    subprocess.run([sys.executable, "tools/defence_first.py"], check=True)
    for name in ("proposal","related","enacted","dutch","nato","singapore"):
        (out/("defence-"+name+".csv")).write_bytes((root/(name+".csv")).read_bytes())
    all_years = []
    for year, p in enumerate([391,324,304,290,294], 2021):
        key = f"DEFCZ{year-2000}"
        text = (raw/(key+".txt")).read_text().split("\f")[p-1]
        annex = 80 if year == 2021 else 29
        assert f"Příloha č. {annex}" in " ".join(text.split())
        entries = [l.strip() for l in text.splitlines() if l.strip()]
        amounts = []
        for i, l in enumerate(entries):
            if re.match("(?:Celkový v|V)ojenský materiál strategického významu", l):
                if len(amounts)<3:
                    assert entries[i-1] == ["Investiční zálohy","Neinvestiční zálohy - krátkodobé",
                                            "Neinvestiční zálohy - dlouhodobé"][len(amounts)]
                amounts.append(D(re.search(r"(\d[\d ]*,\d\d)$",l)[1].replace(" ","").replace(",",".")))
        assert len(amounts) == 4 and sum(amounts[:3]) == amounts[-1]
        all_years.append([year,*amounts,key,p,annex])
    save("stock", "year capital_czk current_short_czk current_long_czk total_czk source pdf_page annex", all_years)

def dutch():
    ageing = []
    for yr in range(2022,2026):
        for account in "XK":
            key = f"DENL{yr-2000}{account}" if yr<2025 else f"DENL{account}25"
            tree = html.fromstring((raw/key).read_bytes().decode())
            tab, = [t for t in tree.xpath("//table") if "Jaar van ontstaan" in t.text_content()
                     and "Afgerekende voorschotten" in t.text_content()]
            cells = [[" ".join(c.text_content().split()) for c in r.xpath('./td|./th')] for r in tab.xpath(".//tr")]
            assert len(cells)==7 and str(yr) in cells[0][1]
            for label,*v in cells[1:]:
                # Printed empty cells remain empty. Treat as zero only for row identities.
                vals = [int(re.sub("[€ .]","",n)) if n else "" for n in v]
                a,b,c,d = [n or 0 for n in vals]
                assert a+b-c==d
                ageing.append([key,account,yr,label,*vals])
    save("age","source account year printed_origin opening_eur_k new_eur_k settled_eur_k closing_eur_k",ageing)
    bridges = []
    for year,pensions in [(2024,1486900),(2025,1479100)]:
        x,k = [r[7] for r in ageing if r[2]==year and r[3]=="Totaal"]
        bridges.append([year,x,k,x+k,pensions,x+k-pensions])
    save("scope","year x_eur_k k_eur_k sum_eur_k reported_pensions_wachtgelden_eur_k subtraction_test_eur_k",bridges)

def options():
    # Compare the same good on the same date. A deposit reduces the amount due.
    rows = []
    for bp, months, paid, cut, fee in product((0,250,470,490,700), (3,6,12,18,24,36),
                                    (10000000,40000000,80000000), (0,2000000,4000000,8000000), (0,200000)):
        factor = (1+D(bp)/10000)**(D(months)/12)
        cost = paid*(factor-1)+fee*factor
        rows.append([100000000,100000000-cut,paid,fee,bp,months,money(cost),money(cut-cost)])
    save("terms","later_price_czk contract_price_czk advance_czk upfront_cost_czk rate_bp months "
         "cost_at_delivery_czk advantage_at_delivery_czk",rows)
    reviews = []
    for hourly in (750,1000,1250):
        for title,setup,files,hrs,close in [("ledger",24,0,0,16),("sample",40,24,4,24),
                                             ("expanded",60,60,5,40)]:
            reviews.append([title,hourly,setup,files,hrs,close,setup+files*hrs+close,
                            hourly*(setup+files*hrs+close)])
    save("review","option assumed_czk_hour setup_hours files hours_each close_hours hours cost_czk",reviews)

if __name__ == "__main__":
    with (root/"replication.csv").open() as f:
        for r in csv.DictReader(f):
            assert hashlib.sha256((raw/r["key"]).read_bytes()).hexdigest()==r["sha256"],r["key"]
    czech()
    dutch()
    options()
