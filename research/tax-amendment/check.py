"""Reproduce the recorded vote intersections for Print 910, without listing names.

From the repo root, use --manifest to list inputs for tools/collect.py.
Use --raw to repeat all joins against those files in .cache. The ordinary
check uses only the published aggregate cells and the reading list.
"""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import re
import sys

here = Path(__file__).parent
records = list(csv.DictReader((here / "readings.csv").open()))
by_id = {r["id"]: r for r in records}
assert len(by_id) == len(records)
if "--manifest" in sys.argv:
    for r in records:
        print(r["id"], r["url"])
    sys.exit()

text = " ".join(p.read_text() for p in here.glob("*.md"))
for key in by_id:
    assert re.search(r"\b" + key + r"\b", text), key
keys = ["KPJ7", "KPM1", "KPB1", "KP63", "KPC3V", "KPC4V"]
# yes, no, abstained, excused as recorded by the Chamber.
tallies = [(53, 30, 18, 99), (66, 26, 9, 99), (40, 20, 41, 99),
           (29, 48, 24, 99), (68, 28, 6, 98), (70, 22, 12, 96)]
assert all(sum(row) == 200 for row in tallies)
joint = {}
for r in csv.DictReader((here / "rolls.csv").open()):
    pair = r["credit"], r["rate"]
    assert pair not in joint and set(pair) <= set("ANZM")
    joint[pair] = [int(r[k]) for k in "ANZM"]
    assert min(joint[pair]) >= 0
assert len(joint) == 16
for i in [0, 1]:
    assert tuple(sum(sum(v) for pair, v in joint.items() if pair[i] == flag)
                 for flag in "ANZM") == tallies[i]
assert tuple(map(sum, zip(*joint.values()))) == tallies[4]
assert joint["A", "A"] == [24, 1, 3, 0]
assert sum(v[0] for pair, v in joint.items() if pair[1] == "A") == 61
# CZK tenths of a billion, to avoid float rounding.
assert -857 + 5 == -852 and -852 + 60 == -792 == -521 - 200 - 71
assert 87 + 31 + 12 == 130
assert 66 + 63 + 145 == 274 and 145 * 2 > 274
if "--raw" in sys.argv:
    cache = Path(".cache")
    for r in records:
        p = cache / r["id"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"], p
    def norm(k):
        return " ".join((cache / (k + ".txt")).read_text().split())
    votes = {}
    for k, expected in zip(keys, tallies):
        raw = (cache / k).read_bytes()
        matches = re.findall(rb'<li><span class="flag [^"]+">([A-Z0])</span> <a href="detail\.sqw\?id=([0-9]+)&', raw)
        votes[k] = {int(person): flag.decode() for flag, person in matches}
        assert len(votes[k]) == len(matches) == 200, k
        assert tuple(Counter(votes[k].values())[f] for f in "ANZM") == expected
        assert set(votes[k]) == set(votes[keys[0]])
    counts = Counter((votes["KPJ7"][i], votes["KPM1"][i], votes["KPC3V"][i])
                     for i in votes["KPJ7"])
    for pair, row in joint.items():
        assert [counts[pair + (f,)] for f in "ANZM"] == row
    yes = {k: {i for i, f in v.items() if f == "A"} for k, v in votes.items()}
    assert Counter(votes["KP63"][i] for i in yes["KPM1"]) == {"N": 47, "Z": 19}
    assert len(yes["KPM1"] & yes["KPB1"]) == 16
    assert len(yes["KPC3V"] & yes["KPC4V"]) == 46
    assert all(f + " Jan Řehounek" in norm(k) for k, f in zip(keys, "NZNNAA"))
    assert "u hlasování číslo 26 jsem hlasoval pro" in norm("KPD39")
    assert all(s in norm("KPC2A") for s in ("na 2 roky", "-85,7", "-85,2", "-79,2"))
    assert "87 mld." in norm("KPD41") and "31 mld." in norm("KPD41") and "12 mld." in norm("KPD41")
    assert all(s in norm("KPMC") for s in ("6,6 mld.", "6,3 mld.", "14,5 mld.", "-27,4 mld.",
                                         "78,5 mld.", "11,7 mld.", "48,2 mld."))
    print("Source hashes, 1,200 recorded positions, overlaps and account figures verified.")
print("Print 910 aggregate cross-tabulation and fiscal arithmetic checked.")
# Dutch revisions against the previous proposal, EUR millions.
rows = list(csv.DictReader((here / "dutch.csv").open()))
assert len(rows) == 11
assert [sum(int(r[y]) for r in rows) for y in ("2019", "2020", "2021")] == [23, 27, -25]
assert sum(int(r["2021"]) for r in rows[1:]) == -1936
assert sum(int(rows[i]["2021"]) for i in [4, 5, 6, 7, 8, 10]) == -87

def scheduled(profit):
    # Evaluate all three enactments for the same hypothetical 2021 base.
    return [(150 * min(profit, t) + rate * max(0, profit - t)) / 1000
            for t, rate in ((200000, 205), (200000, 217), (245000, 250))]

assert scheduled(220000) == [34100, 34340, 33000]
assert scheduled(400000) == [71000, 73400, 75500]
if "--raw" in sys.argv:
    table = norm("KPNR2").split("Handhaven dividendbelasting ", 1)[1].split("Totaal", 1)[0]
    table = table.replace("– ", "-").replace(".", "")
    for r in rows:
        values = " ".join(r[y] for y in ("2019", "2020", "2021"))
        assert values in table, r
        table = table.split(values, 1)[1]
    assert "15% in 2020" in norm("KPNR1") and "in 2021 15% en 20,5%" in norm("KPNR1")
    assert "-191 -1911 -1911 -1911 Hoog" in norm("KPNCERT")
    for k, s in (("KPNL505", "€ 200.000 – 15% € 200.000 – € 30.000 20,5%"),
                 ("KPNL19", "€ 200 000 – 15% € 200 000 – € 30 000 21,7%"),
                 ("KPNL20", "€ 245 000 – 15% € 245 000 – € 36 750 25%")):
        assert s in norm(k), k
print("Dutch cabinet table and three prospective 2021 tax schedules checked.")
# Amounts in Singapore dollars. The illustrative tax figures concern a
# standard-rated supply and an election. IRAS example 19 is outside scope.
assert 1000 * 9 == 9000
assert 200 * 8 + 800 * 9 == 8800
assert 4000 / (40000 * 0.02) == 5
assert round(4000 / (44000 * 0.02), 2) == 4.55
if "--raw" in sys.argv:
    assert "8% for the period from 1 January 2023 to 31 December 2023" in norm("KPSG35A")
    assert "9% from and including 1 January 2024" in norm("KPSG35A")
    guide = norm("KPSGG24")
    first = guide.split("Example 4: Basic Tax Point straddles rate change")[1].split("3.3 Payments")[0]
    assert all(v in first for v in ("$200", "$800", "8%", "9%", "elect"))
    assert "no GST is chargeable" in guide.split("Example 19:")[1].split("Example 20:")[0]
    assert "3,000 appeals" in norm("KPG290") and "2024 GSTV" in norm("KPG290")
    assert "0.70" in norm("KPSGFEES") and "1 July to 31 Dec 2024" in norm("KPSGTRA")
    assert all(v in norm("KPG787") for v in ("$7.5 million", "$5 million", "45%", "250 fees"))
print("Singapore tax and household illustrations checked.")
