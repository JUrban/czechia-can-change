# A reference year that changes the apparent increase by CZK 37 billion

Print 280/0, Chamber of Deputies, approved in resolution 353 on 6 November 2026. Working check of the published 2026 plans, 30 December 2026. See SEHP, SEHPFP, SEHPB, SEHPBP and SEHPAP in [sources](../../evidence/sources.csv). The 2025 figures in the comparison are estimates made for planning. They must not be relabelled audited results.

## Reproduce the comparison

1. Open the [annex in the Chamber](https://www.psp.cz/sqw/text/tiskt.sqw?o=10&ct=280&ct1=0). Use t0280b0 in both spreadsheet and PDF form. Compare physical page 11 with worksheet 5, table 2, rows 7–12 and 14–20. Rows cover components and their totals. Never sum them vertically.
2. In [base-years.csv](base-years.csv) the money unit is CZK million. For receipts in row 7, actual 2023 (BG) was 467,520.850, actual 2024 (BJ) was 504,667.887 and estimated 2025 (BM) was 530,923.842. The printed difference (BN) is 63,402.992 and the index (BO) is 113.562. Both match 2023 as the base. For the labelled 2024 base the corresponding answers are **26,255.955 and 105.203**. The increase was projected at 5.20% on that base, compared with 13.56% implied by the printed index. The annual levels themselves are unchanged.
3. All 13 pairs match the earlier year to a tolerance of 0.000001 in the underlying workbook. All 13 differences and indices also agree with the PDF after allowing for the displayed precision. Conversely the 2026 comparison in BQ and BR uses the expected 2025 value as labelled throughout. The public file contains values. It cannot establish the editing process behind them, or any effect on a vote or patient. Request a corrected comparison with a version history. Retain the original.

## A second test matters more for operations

The seven insurer rows in [insurers.csv](insurers.csv), in CZK **thousand** except persons, codes and days, agree with the aggregate. Use table 1 rows 7–13, then check row 15 and the fund balances in table 1b columns B–H and K. The expected 2025 and planned 2026 amounts include other activities. The number of days divides the closing basic fund bank balance by expenditure on services from that fund divided by 365. It excludes other funds, later receipts and payment timing.

|CZK billion|Expected 2025|Plan 2026|
|---|---:|---:|
|Total receipts|530.924|555.816|
|Total spending|539.430|570.764|
|Balance|−8.506|−14.947|
|Provider bills past due at year end|1.252|5.298|
|Provider bills within terms at year end|77.428|83.009|

Using the unrounded numbers, subtract the **change** in overdue provider liabilities from the planned 2026 balance. This gives −18.993 billion, consistent with the authors' approximately −19 billion on pp. 3, 10 and 25. This stress calculation assumes the increase was paid. It is not a full accrual reconciliation. Do not subtract the whole closing stock, all bills within terms or uncollected amounts owed to the insurer. Insurer 201 illustrates why. Its planned balance was positive by CZK 28.431 million while overdue provider amounts were projected to reach CZK 2.998 billion. Obtain current payment dates, any dispute and the services at risk before attributing harm.

## Do not update an old projection by changing one cell

VZP's 2025 [basic fund report](vzp-bank.csv) shows a closing balance of CZK 9.204 billion against an initial plan of 2.939 billion. The expected figure used in print 280 was 6.260 billion. The actual opening amount plus receipts minus expenses gives the reported closing balance exactly in thousands. VZP annual report pp. 78, 81–82, SEVR. This alone is reason to seek a current settlement schedule.

In the November 2025 [outlook](vzp-outlook.csv), the 2028 cash gap excluding other activity is CZK 6.937 billion. The narrative near CZK 13.4 billion includes a projected CZK 6.513 billion of late provider claims. That projection used a 2027 state payment per person of CZK 2,237. The December act and VZP guidance now give 2,368. On a constant million qualifying people the change against the assumption is CZK 1.572 billion per year. State contributions enter redistribution across insurers under Act 592/1992 §20. We cannot assign that sum to VZP or infer its present shortfall. See SEVP, SEVP2, SEHPP, SEHPA, SEHP2 and TXCZH.

## Rebuild

Collect the source IDs SEHPB, SEHPBP, SEVP2 and SEVR with tools/collect.py from their registered fetch URLs. Check the SHA-256 values against the register. From the repository root run `python3 tools/sequence_health.py tmp/insurer-copy` and compare the four files with the originals. No individual bills, confidential financial reports or patient records were used.
