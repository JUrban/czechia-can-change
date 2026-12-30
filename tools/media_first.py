"""First review of Czech public media bills, FY2027 money and peer comparability."""
from pathlib import Path
import hashlib, json, csv, re
from lxml import html

root=Path("research/media")
keys="MEHP201 ME201 ME201D MEHP231 ME231 ME2312 MECM2 MEFEEL MECTF METV25 METVB2 METVB MEUNLB MESGQ".split()
with (root/"first-inputs.csv").open("w") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["key","url","retrieved","sha256"])
    for k in keys:
        item=json.loads(Path(".cache",k+".meta").read_text())
        assert hashlib.sha256(Path(".cache",k).read_bytes()).hexdigest()==item["sha256"]
        w.writerow([k,item['url'],item["date"],item["sha256"]])
def content(key,page=None):
    s=Path(".cache",key+".txt").read_text()
    if page:s=s.split("\f")[page-1]
    return " ".join(s.split())
for k in ["MEHP201","MEHP231"]:
    assert "od 12. ledna 2027" in content(k) and "30. prosince 2026" in content(k)
assert "prvním dnem kalendářního měsíce" in content("ME201",3)
assert "přerušuje projednávání" in content("MECM2")
assert "1. ledna 2027" in content("ME231",3)
def grant(page):
    return int(re.search(r"Příspěvek pro rok 2027 činí celkem ([0-9 ]+) Kč",content("ME231",page))[1].replace(" ",""))
tv,radio=grant(1),grant(2)
assert (tv,radio)==(5741826000,2065766000)
with (root/'as-drafted.csv').open("w") as f:
    w=csv.writer(f,lineterminator="\n")
    w.writerow(["hypothetical_month_2027","television_czk","radio_czk","combined_czk"])
    tot=0
    for m in range(1,13):
        def paid(g):
            regular=(g+11)//12
            return regular if m<12 else g-11*regular
        t,r=paid(tv),paid(radio)
        w.writerow([m,t,r,t+r])
        tot+=t+r
    assert tot==7807592000
s=html.fromstring(Path(".cache/MECTF").read_bytes().decode())
entries=[[int(''.join(i.text_content().split()))*1000 for i in tr[2:]] for tr in s.xpath('//tr') if tr[0].text_content().strip()=='příjem z televizních poplatků' and len(tr)==7]
assert len(entries)==1
assert entries[0][-2:]==[tv,6337872000]
assert '6 337 872' in content("METV25",149)
assert '6 730 000' in content("METVB2",5)
assert '7 050 000' in content("METVB",5)
p=content("METVB",20)
for n in ["141 671","-32 598","109 073"]:assert n in p
net=(141671-32598)*1000
gap=7050000000-tv
assert gap-net==1199101000
print("TV fee receipts less proposed grant, assuming full years. Gross difference",gap,"after full net collection line",gap-net)
nl=content("MEUNLB").split("Tabel 71 Budgettaire gevolgen van beleid art. 15")[1]
assert "Landelijke publieke omroep 980.285 1.001.655 887.440 891.878 895.730 915.254 931.035" in nl
assert "$696.91 million" in content("MESGQ",5)
assert "79.8 77.9 78.5 75.0" in content("MESGQ",9)
print("Separate Dutch central budget and Singapore ministry programme denominators checked.")
