# Má jediný zájemce dostat zakázku?

Podklad pro přípravu rozhodnutí, 31. prosince 2026. **Pracovní verze pro posouzení.** Přílohy k [doporučení vládě](../succession/brief.md). [Přehled pramenů](readings.csv) · [Šest nizozemských oznámení](notices.csv)

Obec čeká na nabídky na službu, kterou nemůže ze dne na den přerušit. Někdo se při poradě zeptá, co budeme dělat, když přijde jediná. Dobrá první otázka pro ředitele odboru zní **„Můžeme ještě něco změnit na podmínkách?“** Na odpovědi závisí, jak může pomoci zkušenější kolega.

1. **Ještě připravujeme zakázku.** Vytáhněte jednu spornou podmínku. Co se minule při plnění skutečně pokazilo? Bránila by tomu? Jak může schopnost vyřešit problém doložit někdo, kdo zatím pracoval jinde? [Nizozemský spor o tlumočení](tolken.md) umožňuje sledovat vyřazenou možnost, změněné rozdělení práce a jednu chybějící část. Zjistěte, zda různí zprostředkovatelé nepočítají se stejnými lidmi ve stejnou dobu.
2. **Lhůta ještě běží.** V otevřeném nadlimitním řízení čtěte § 99. Jestliže přípustná změna může rozšířit okruh možných účastníků, musí od odeslání změny zbývat nejméně celá původní délka lhůty. Předem určete, kdo do té doby a po vyhodnocení zajistí službu. Při nepřípustné změně to pouhé přidání dnů nevyřeší.
3. **Lhůta uplynula.** [Český případ](rok.md) trval od konce lhůty do rozhodnutí o zrušení 390 dní. Rozpoznejte, kdy má další zkouška ještě smysl. [Kdo je pořád účastníkem?](pravo.md) porovnává pět změn zákona, jiné účinky rozhodnutí a odeslání a původ poslední změny ve Sněmovně.
4. **Vyhodnocujeme nebo už platíme.** [Singapurský audit](singapore.md) vysvětluje, proč bylo rozumné bát se změny dodavatele a proč schvalovatel přesto potřeboval vidět podrobné hodnocení. Vyzkoušejte nového vedoucího i na rozdílu mezi objednaným, dodaným a fakturovaným množstvím. Nechte ho zjistit, co se stalo s lidmi, pro které mělo jídlo přijít.

Pro první dvě situace ověřte předběžnou tržní konzultaci a její zachycení v dokumentaci podle § 33 a § 36 odst. 4, pravidla pro části podle § 35, zákaz bezdůvodných překážek podle § 36 odst. 1 a postup při změně podle § 99 zákona č. 134/2016 Sb. [HCZKS]. Předem připravte kritéria spojená s předmětem zakázky a pravidla hodnocení podle § 115 a § 116. Ověřte účinné znění, režim a zvláštní podmínky konkrétního případu s právníkem. Země mají jiné právo i jiné možnosti přezkumu.

## Co už umí český kraj

[Tři firmy, stejná cena, žádná smlouva](leky.md) sleduje nákupy šesti nemocnic v Moravskoslezském kraji. Projděte si [541 kategorií](categories.csv) a rozlište, co se dá zjistit z veřejného profilu a co musí lékárník doložit z jiného záznamu. [Reprodukce v Pythonu](https://github.com/JUrban/czechia-can-change/blob/main/research/procurement/profiles.py).

[Kolik stojí pátý podpis](univerzita.md) ukazuje, jakou část ceny převáží jediná reference při nákupu úklidu na Univerzitě Karlově a kdo má zjistit, zda pracovníci dostali slíbenou mzdu. [Jak se uklidí na 150 procent](kontrola.md) postupuje od předběžné konzultace k výpočtu měsíčního snížení ceny v Jihomoravském kraji. [Řádky o platbách](payments.csv) · [Ověření dokumentů a výpočtů](https://github.com/JUrban/czechia-can-change/blob/main/research/procurement/cleaning.py).

## Co rozhodne o příštím nákupu

[Zkouška pro budoucího vedoucího](porada.md) začíná dvacet minut před poradou na kraji. Proč stejný návrh vychází ekonomovi jako příležitost ušetřit 30 tisíc Kč a vedoucí provozu jako ztráta 18 tisíc? [Rozbor studie o české reformě](price.md) zkouší nejsilnější námitku proti doporučení sdílet zkušeného nákupčího. Dokáže takový člověk něco změnit tam, kde dnešní uspořádání vyhovuje dodavateli i zadavateli?

[Druhý nákup už povede kolegyně](druhy.md) navrhuje, jak využít zkušenosti Plzeňského a Libereckého kraje i nabídku ministerstva. Vyzkoušejte ve čtyřech případech, zda někdo umí po odchodu poradce udělat obtížné rozhodnutí sám.

## Reproducing the file checks

Run `python3 research/procurement/check.py` from the repository. The optional `--raw` check uses the local copies of the 112 documents and their text extracts. To acquire the listed public documents, use the repository collector with openpyxl, lxml, curl and pdftotext installed. The two compressed workbooks alone total about 148 MB. Use an empty cache to compare a fresh acquisition with the original fingerprints. Sources may change or become unavailable.

```sh
python3 -c 'import csv
for row in csv.DictReader(open("research/procurement/readings.csv")):
    print(row["id"], row["url"])' > /tmp/handbook-purchase-sources.txt
python3 tools/collect.py /tmp/handbook-purchase-sources.txt
python3 research/procurement/check.py --raw
python3 research/procurement/profiles.py --raw
python3 research/procurement/cleaning.py --raw
```

The cleaning script independently reads the cell expressions, bounds and cached values, without executing workbook code. It reconstructs a hypothetical inspection and directly compares 41 profile rows with the saved snapshot. The hospital script compares category fields, keeping the labels in the original language. Both also run offline without the flag.

The check reads all 129,370 and 198,334 data rows from the respective OpenData sheets and keeps the twelve rows belonging to three selected reference numbers. It checks column BH within each procedure. Matching the subject of one procedure with a lot in another still requires judgement. An unchanged PDF fingerprint verifies the version read, and a phrase match checks the locator. Neither verifies the legal reading, gives supplier costs or establishes why a firm stayed out. The same Czech decision is available as both webpage and PDF. Count that as one case.
