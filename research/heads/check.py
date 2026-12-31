"""Reproduce the worked examples. Optional --raw uses the researcher's local source cache."""
import csv
from hashlib import sha256
from math import exp
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def rank(ballots):
    """For the eight-seat example only. Chair first. All candidates already found suitable."""
    assert 5 <= len(ballots) <= 8
    chair = ballots[0]
    assert len(set(chair)) == len(chair) >= 2
    assert all(sorted(b) == sorted(chair) for b in ballots)
    sums, keys = {}, {}
    for c in chair:
        places = sorted(b.index(c) + 1 for b in ballots)
        sums[c] = sum(places[1:-1])
        keys[c] = (sums[c], -places.count(1), chair.index(c))
    return sums, min(chair, key=keys.get)


def examples():
    four = 5 * ["ABCD"] + 3 * ["BCDA"]
    assert rank(four) == (dict(A=12, B=10, C=16, D=22), "B")
    three = [b.replace("D", "") for b in four]
    assert rank(three) == (dict(A=10, B=10, C=16), "A")
    tie = 4 * ["AB"] + 4 * ["BA"]
    assert rank(tie) == (dict(A=9, B=9), "A")
    assert rank(tie[::-1]) == (dict(A=9, B=9), "B")
    # Inspection report. Percentages in tenths of a point. Different stages and bases.
    assert 248 + 133 + 71 + 69 == 521
    assert 764 + 169 == 933 != 910
    assert 89 - 48 == 41
    for sizes, totals, ratio in [
        ([(340, 188), (227, 94), (245, 90)], (812, 372), 2.18),
        ([(492, 159), (500, 186)], (992, 345), 2.88),
    ]:
        assert tuple(map(sum, zip(*sizes))) == totals
        assert round(totals[0] / totals[1], 2) == ratio
    assert (6 * 2 + 4) * 750 == 12000
    # Hospital illustration per 1,000. No extrapolation to Czech volumes.
    changes = [10 * y * (1 - exp(b)) for y, b in [(2.58, -.081), (3.87, -.054)]]
    assert all(round(d, 1) == 2.0 for d in changes)
    lo, hi = (round(.040 + sign * 1.96 * .075, 3) for sign in (-1, 1))
    assert (lo, hi) == (-.107, .187) and lo < -.082 < 0 < hi
    print("Ranking examples, inspection tables, staff hours and two study illustrations checked.")


def school_cover():
    from datetime import date
    from math import ceil
    def d(month, day):
        return date(2026, month, day)
    assert (date(2012,7,1)-date(2012,4,18)).days == 74
    assert (d(5,5) - d(3,24)).days == 42
    assert d(3,26) < d(4,1) < d(4,14) < d(4,28) < d(5,5)
    assert (d(5,15)-d(5,5)).days == 10 and (d(5,7)-d(5,5)).days == 2
    assert (d(6,1)-d(4,28)).days == 34
    assert round((57-5)/57*100,1)==91.2
    assert 5000 < 2*6000 and 10000 < 2*6000 < 25000
    for original, total, price, people in [(22,116,81200,6),(11,72,50400,3)]:
        # Demand in each week before the absence minus what the covering teacher still teaches.
        lost = [original+7-(original if w<=4 else 7) for w in range(1,9)]
        assert sum(lost)==total and sum(lost)*2*350==price
        assert ceil(max(lost)/4)==people
    print("Two meeting sequences, reference headcounts and eight-week teaching examples checked.")


def postings(text):
    """Check table positions in the layout-preserving PDF extraction, without saving names."""
    parts = re.split(r"(?m)^[ \t]*(\d+)\.[ \t]+", text)
    rows = {int(i): " ".join(block.split()) for i, block in zip(parts[1::2], parts[2::2])}
    assert list(rows) == list(range(1, 50))
    new = False
    first = []
    for i, before in enumerate(parts[::2][:-1], 1):
        if "Newly Appointed Principals" in before:
            new = True
        if "Rotational Posting of Principals" in before:
            new = False
        if new:
            first.append(i)
    assert first == [*range(11, 17), *range(43, 50)] and len(first) == 13
    for i, destination, origin in [
        (46, "Jiemin Primary", "Vice-Principal, Hai Sing Catholic School"),
        (17, "Canossa Catholic", "Principal, Jiemin Primary"),
        (19, "Damai Primary", "Principal, Canossa Catholic Primary"),
        (41, "Yishun Primary", "Principal, Damai Primary"),
        (40, "Woodlands Primary", "Principal, Yishun Primary"),
        (49, "Si Ling Primary", "Vice-Principal, Hai Sing"),
        (28, "Kong Hwa", "Principal, Si Ling Primary"),
    ]:
        assert rows[i].startswith(destination) and origin in rows[i], i
    assert "Catholic School" in rows[49]
    assert sum("Vice-Principal, Hai Sing" in row for row in rows.values()) == 2
    print("49 announcement rows, 13 first appointments and 7 role links checked.")


def sources(raw):
    with (HERE / "readings.csv").open(encoding="utf-8") as file:
        entries = list(csv.DictReader(file))
    notes = "\n".join(p.read_text(encoding="utf-8") for p in HERE.glob("*.md"))
    refs = set(re.findall(r"\b(?:RCS|LTG|HDS)[0-9]+\b", notes))
    assert len(entries) == len(refs) == 64 and refs == {r["id"] for r in entries}
    for r in entries:
        assert all(r.values()) and r["url"].startswith("https://")
        assert re.fullmatch("[0-9a-f]{64}", r["sha256"])
    print("64 cited records checked.")
    if not raw:
        return
    cache = HERE.parents[1] / ".cache"
    for r in entries:
        assert sha256((cache / r["id"]).read_bytes()).hexdigest() == r["sha256"], r["id"]
    def read(key):
        return (cache / (key + ".txt")).read_text(encoding="utf-8")
    postings(read("RCS81"))
    for key, fragments in {
        "RCS62": ["ředitele jiné jím zřizované školy", "běh jeho stávajícího šestiletého období"],
        "RCS63": ["alespoň pět členů komise včetně předsedy", "jedno nejlepší a jedno nejhorší", "nejvíce prvních míst"],
        "RCS67": ["43,9", "24,8", "13,3", "7,1", "6,9", "76,4", "16,9", "(91 %)", "v 89 % případů", "ve 48 % případů", "necelých 8 %"],
        "RCS68": ["812 372 2,18", "992 345 2,88"],
        "RCS64": ["mění se tímto jmenováním také jeho pracovní poměr", "novou pracovní smlouvu", "v tomto případě jde o jmenování na dobu neurčitou"],
        "RCS65": ["na které má být dočasně jmenován"],
        "RCS149": ["21 Cdo 2683/2015", "27.8.2012", "absolutně neplatným právním úkonem"],
        "RCS158": ["21 Cdo 2668/2012", "aniž byla statutárním zástupcem", "k rozvázání pracovního poměru"],
        "RCS165": ["také jmenování na vedoucí pracovní místo", "změněn na dobu určitou"],
        "RCS166": ["přitom rozhoduje stav, jak se jeví veřejnosti"],
        "RCS178": ["4 roky pro ředitele základní školy", "ve výzkumu a vývoji"],
        "RCS162": ["8 C 160/2016", "jen doporučení", "minimálně 3 nabídek", "v srpnu 2016"],
        "RCS172": ["8 C 160/2016", "16 Co 260/2021-675", "18. 7. 2016 i výpověď ze dne 29. 7. 2016 jsou neplatné"],
        "RCS179": ["16 Co 260/2021-675", "21 Cdo 2871/2022-618", "21 Cdo 1250/2024-707", "zjevně neopodstatněná"],
        "RCS70": ["13 newly appointed", "other 36 educators"],
        "RCS101": ["24 November 2026", "Tan Phuay Boon"],
        "RCS104": ["17 December 2026", "Tan Phuay Boon"],
        "RCS117": ["30 December 2026", "Shereen Wong Mingrui"],
        "RCS40": ["0.040 0.041", "0.075)", "-0.033", "-0.037"],
        "HDS93": ["předběžné dohody", "od 1.2.2012", "od 1.7.2012"],
        "HDS96": ["4. Sejmutý záměr"],
        "HDS97": ["RM revokuje usnesení č. 4.1.", "Jmenuje konkursní komisi"],
        "HDS100": ["18.04.2012", "s účinností od 01.07.2012"],
        "HDS145": ["26.03.2026", "31.03.2026", "05.05.2026", "15.05.2026", "19.05.2026", "01.06.2026"],
        "HDS148": ["0089/26-R", "Podpora uvádějícího ředitele", "26. 3. 2026 ve 14.00"],
        "HDS124": ["0210/26-R", "od 28. 4. 2026"],
        "HDS128": ["0281/26-R", "od 1. 6. 2026"],
        "HDS149": ["24. 3. 2026", "1. 4. 2026", "5. 5. 2026", "písemně seznámena dne 7. 5. 2026"],
        "HDS118": ["od začátku pátého týdne", "I 2.1. učitel I I 22 I", "10 až 18 I 7 I", "7 až 14 I o 11 hodin týdně"],
        "HDS123": ["po dobu delší než 4 týdny", "od prvého dne"],
        "HDS157": ["dvojnásobku průměrného hodinového výdělku"],
        "HDS168": ["21 Cdo 2964/2023", "nejpozději 2 týdny předem"],
        "HDS179": ["na 300 ředitelů", "rozsahu 450 ředitelů"],
        "HDS183": ["Delegování agend", "Distribuované", "1.4.1"],
        "HDS86": ["57 škol", "54 škol", "celkem 5 škol", "není předmětem zájmu této zprávy"],
        "HDS24": ["recht op terugkeer", "proefperiode van maximaal twee jaar", "Dit lid komt per 1 februari 2026 te vervallen"],
        "HDS91": ["€ 10.000", "€ 25.000", "gehele looptijd", "Aanstelling personeel"],
        "HDS137": ["Kweekvijver schoolleiders PO"],
        "HDS29": ["50% or less", "Level 2 instructor"],
        "HDS57": ["31 March 2023", "resume in full"],
        "LTG34": ["−0.081 −0.054", "2.58 3.87"],
    }.items():
        body = " ".join(read(key).split())
        for part in fragments:
            assert part in body, (key, part)
    assert "Shereen Wong" not in read("RCS101")
    print("64 source digests and selected text fragments checked.")


if __name__ in ("__main__", "<run_path>"):
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are active")
    import sys
    examples()
    school_cover()
    sources("--raw" in sys.argv)
