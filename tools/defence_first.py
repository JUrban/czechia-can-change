"""Reconcile public spending aggregates before comparing defence budgets."""
import csv, hashlib, json, re
from decimal import Decimal as D
from pathlib import Path

root = Path("research/defence")
cache = Path(".cache")
keys = ("MECZEXP3 DECZ1 PWFIN CZRFLD DEFCZ24 DEFCZ25 DENKU25P DENKUA DEFACA DEFACC DEFACG DEFACH "
        "DENATO3 DENAT26 DENLX DEFINX DEFRN DESGJ DESGAU DESGPU DEAGO").split()

def save(name, header, rows):
    with (root/(name+".csv")).open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header.split())
        out.writerows(rows)

def lines(key, page=None):
    text = (cache/(key+".txt")).read_text()
    if page:
        text = text.split("\f")[page-1]
    return [l.strip() for l in text.splitlines() if l.strip()]

def normalized(key, page=None):
    return " ".join(" ".join(lines(key, page)).split())

def cz(s):
    return D(s.replace(" ", "").replace(",", "."))

with (root/"first-inputs.csv").open() as f:
    sources = {r["key"]: r for r in csv.DictReader(f)}
assert set(sources) == set(keys)
for k in keys:
    m = json.loads((cache/(k+".meta")).read_text())
    assert m["url"] == sources[k]["url"]
    assert hashlib.sha256((cache/k).read_bytes()).hexdigest() == sources[k]["sha256"], k

# Use the exact year-end stock for one category in Annex 29. No supplier data.
balances = []
for k, year, page in [("DEFCZ24", 2024, 290), ("DEFCZ25", 2025, 294)]:
    rows = lines(k, page)
    assert "Příloha č. 29" in normalized(k, page)
    amounts = []
    for i, row in enumerate(rows):
        if "Vojenský materiál strategického významu" in row or "Celkový vojenský materiál" in row:
            if len(amounts) < 3:
                assert rows[i-1] == ["Investiční zálohy", "Neinvestiční zálohy - krátkodobé",
                                    "Neinvestiční zálohy - dlouhodobé"][len(amounts)]
            amounts.append(cz(re.search(r"(\d[\d ]*,\d\d)$", row)[1]))
    assert len(amounts) == 4 and sum(amounts[:3]) == amounts[3]
    balances.append([year, *amounts, k, page])
a, b = [r[4] for r in balances]
assert b-a == D("40799151477.63")
assert "71,3 mld. Kč na 112,1 mld. Kč" in normalized("DENKU25P", 46)
assert "nezjistil NKÚ nedostatky" in normalized("DENKUA", 18)
save("advances", "year capital_czk current_short_czk current_long_czk total_czk source pdf_page", balances)
print("Outstanding advances, CZK change", b-a, "percent", round(100*(b/a-1), 2))

# Table 25 of the report accompanying the proposal. Education has a blank in SR 2025.
table = [re.split(r" {2,}", l) for l in lines("MECZEXP3", 56)]
detail = {}
for label, *nums in table:
    if re.match(r"^3\d\d ", label):
        if label.startswith("333 "):
            assert len(nums) == 3
            nums.insert(0, "")
        assert len(nums) == 4
        detail[label[:3]] = [int(cz(n)) if n else None for n in nums]

def values(prefix):
    row, = [nums for label, *nums in table if label.startswith(prefix)]
    return list(map(cz, row))

net = values("výdaje na obranu státu bez EU")
eu = values("výdaje na obranu státu - část EU")
gdp = [int(n*10**9) for n in values("predikce HDP (mld.")]
gross, = [nums[0] for label, *nums in table if label.startswith("celkové výdaje na obranu státu včetně EU")]
gross = list(map(cz, re.findall(r"\d{3}(?: \d{3}){3}", gross)))
assert gross == [x+y for x, y in zip(net, eu)] and len(gross) == 4
residual = [sum(x for x in col if x is not None)-n for col, n in zip(zip(*detail.values()), net)]
assert len(detail) == 17 and residual == [0, 1, 0, 0]
save("proposal", "chapter sr_2025_czk sk_2025_czk sr_2026_czk sr_2027_czk",
     [[k, *v] for k, v in detail.items()] + [["exEU", *net], ["EU", *eu],
        ["includingEU", *gross], ["known_rows_minus_exEU", *residual], ["gdp_first_basis", *gdp]])
broader = []
for row in lines("MECZEXP3", 58):
    if re.match(r"^(3\d\d|ÚSC) ", row):
        broader.append([row[:3], int(cz(re.split(r" {2,}", row)[-1]))])
wide = sum(n for _, n in broader)
assert len(broader) == 11 and wide == 180036608492
assert "180 036 608 492" in normalized("MECZEXP3", 58)
save("related", "chapter_or_local estimate_2027_czk", broader)
assert "up to 1.5%" in normalized("DENATO3") and "at least 3.5%" in normalized("DENATO3")
floor, cap = gdp[3]//50, gdp[3]*15//1000
assert net[3]-floor == 3817847595 and wide-cap == 36975608492
for key, n in [("planning indicator", net[3]), ("additional category", wide),
               ("headline", net[3]+wide), ("fixed assumptions, cap only", net[3]+min(wide, cap))]:
    print(key, n, round(100*n/gdp[3], 3))
print("Ex-EU indicator change", net[3]-net[2], "of which ministry", detail["307"][3]-detail["307"][2])
# The Netherlands publishes this national series with and without Ukraine support.
nl = lines("DENLX")
i = next(i for i, t in enumerate(nl) if t.startswith("Tabel 56 Tabel Defensie-uitgaven"))
assert nl[i+1] == "in miljoenen euro" and nl[i+2:i+7] == list(map(str, range(2027, 2032)))
items = []
for k, pre in enumerate(["Stand defensie-uitgaven O1", "%-bbp", "Wijzigingen", "Stand defensie-uitgaven OB",
                         "Totaal stand", "Totaal militaire", "Toerekeningen", "Reserveringen", "Extracomptabele",
                         "%-bbp", "Stand defensie-uitgaven OB", "%-bbp"]):
    j = i + 7 + k*6
    assert nl[j].startswith(pre)
    def parse(t):
        if t.endswith("%"):
            return cz(t[:-1])
        return int(t.replace(".", "").replace("‒ ", "-"))
    items.append([parse(t) for t in nl[j+1:j+6]])
bridge = []
for yr, numbers in enumerate(zip(*items), 2027):
    old, prior_pct, delta, new, base, ukr, other, reserve, pension, pct, excl, excl_pct = numbers
    components = base+ukr+other+reserve+pension
    assert new-ukr == excl and abs(components-new) <= 1 and abs(old+delta-new) <= 1
    bridge.append([yr, base, ukr, other, reserve, pension, new, pct, excl, excl_pct, components-new, old+delta-new])
assert bridge[0][6:10] == [30216, D("2.36"), 27133, D("2.12")]
save("dutch", "year defence_budgets_eur_m ukraine other_departments reserve pension total incl_pct "
     "excluding_aid excl_pct components_minus_total revision_minus_total", bridge)

# Head J. The development row is printed on the following page.
sg = []
for label, pg in [("OPERATING", 1), ("DEVELOPMENT", 2), ("TOTAL", 1)]:
    row, = [l for l in lines("DESGJ", pg) if l.startswith(label+" EXPENDITURE")]
    amounts = [int(x.replace(",", "")) for x in re.findall(r"\d{1,3}(?:,\d{3})+", row)]
    assert len(amounts) == 5 and amounts[3]-amounts[2] == amounts[4]
    sg.append([label, *amounts])
assert all(a+b == c for a, b, c in list(zip(*sg))[1:])
assert sg[-1][-2] == 24933880000
save("singapore", "class actual_fy24_sgd estimated_fy25_sgd revised_fy25_sgd estimated_fy26_sgd change_sgd", sg)
assert "€ 3,6 miljard door onvoldoende" in normalized("DEFRN")
assert "68 sets" in normalized("DEAGO", 26) and "20 sets" in normalized("DEAGO", 26)
print("Five Dutch draft years and Singapore Head J reconciled.")
# Two page-image tables were visually transcribed. Retain the transcriptions as inputs.
with (root/"enacted.csv").open() as f:
    enacted = {r["chapter"]: int(r["defence_indicator_2027_czk"]) for r in csv.DictReader(f)}
assert sum(enacted.values()) == gross[3] and len(enacted) == 48
assert {k:v[3] for k,v in detail.items() if v[3]} == {
    k:v-(35148462 if k=="307" else 0) for k,v in enacted.items() if v}
with (root/"nato.csv").open() as f:
    common = list(csv.reader(f))[1:]
assert [r[0] for r in common] == ["2024", "2025", "2026"]
assert common[1][2] == "1.86" and "1,86 %" in normalized("DENKU25P",45)
assert "1,99%" in normalized("CZRFLD",48) and "1,30%" in normalized("CZRFLD",48)
print("Cross-checked eleven positive proposed chapters against voted indicators and two Czech historical ratios.")
# Cross-vintage tie-out. G prints thousands to 2 decimals, i.e. nearest CZK 10.
account = normalized("DEFACG", 33)
r = re.search(r"Výdaje na obranu státu ([\d ]+,\d\d) ([\d ]+,\d\d) ([\d ]+,\d\d) ([\d ]+,\d\d) ", account)
assert r
actual = int(cz(r[4])*1000)
assert actual - gross[1] == 1
assert int(cz(r[2])*1000)-gross[0] == -1
assert "8 103 231,37" in normalized("DEFACH", 27)
assert "2,00%" in normalized("DEFACC", 81)
assert "2,02 % HDP" in normalized("DEFCZ25", 18)
print("Actual 2025, including EU, rounded final account G table 8", actual)
