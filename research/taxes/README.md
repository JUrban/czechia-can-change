# Who keeps the gain from an extra shift?

First evidence pass, 30 December 2026. Working notes after edition 0.12.0. The comparison below narrows the next decision. It does not answer the marginal question in the title.

## Where the large gap sits

The European Commission’s June 2026 country reports have a common Table A3.1. At half the respective average wage in 2025 the modelled labour tax wedge for a single person was 37.7% in Czechia, 26.2% in the Netherlands and 31.6% on the simple EU-27 average. At the average wage the figures were 41.4%, 38.6% and 40.0%. The Czech–Dutch difference narrows from **11.5 to 2.8 percentage points**. The first gap was actually wider in 2024 at 12.4 points. The papers use JRC EUROMOD for these estimates. The methodology note warns about comparisons with the older OECD model.

The calculation includes employer-side costs. It compares labour taxation against total labour cost. Halving a country’s average wage does not put people at the same purchasing power, on the same hourly rate or at the same number of hours. The two averages tell us little about the gain from extra hours once benefits are withdrawn. A policy satisfying the average comparison might leave a working parent worse off on the next shift.

## Which Czech instruments deserve testing

- **NERV, p. 11.** The working proposal favours contribution relief at low pay with offsets elsewhere. One reason for considering health contributions is to leave pension calculations intact. On the other side of the ledger, identify the lost health insurance income and the cost of replacing it. The screening paper already asks insurers to provide additional services.
- **IDEA at CERGE-EI, study 4/2022, p. 1.** Kalíšková and Šoltés modelled the 2022 effect of the December 2020 and July 2021 changes against a no-change counterfactual. The roughly CZK 116 billion difference and monthly employee savings near CZK 500 for the bottom fifth versus 4,000 for the top fifth are historical estimates. A tax credit someone cannot exhaust may miss precisely the group of interest. A refundable credit and a contribution rebate need separate tests.
- **PAQ Research, November 2024, p. 7.** The balanced and savings variants had estimated annual fiscal effects of minus CZK 15.8 billion and minus 4.3 billion, with 78% and 70% of employees gaining against the then-current rules. Rebuild under the new baseline. A package includes offsetting provisions. Do not book the old net estimates as the cost of one provision now.
- **PAQ Research, 19 May 2025.** The survey reports burdens of 40.3% and 38.9% in the lowest and highest active-income fifths. The survey asked 1,310 respondents and used online quota sampling with weighting. It includes consumption taxes, property tax, some benefits and imputed rent in the income base. These results concern a different population and a broader tax concept than the single-worker wedge. A 1.4-point difference in point estimates alone cannot establish a precise degree of regressivity.
- **Singapore Workfare Income Supplement.** The Ministry of Manpower describes automatic monthly cash and CPF payments to eligible employees and platform workers, annual payments for eligible self-employed people and age and citizenship conditions. Cash that pays for travel and deferred retirement saving solve different problems. The income threshold on the neighbouring training section is for Workfare Skills Support. Leave WIS eligibility calculations open until the CPF terms can be checked.

## Before proposing rates

Price a monthly refundable credit, a contribution rebate and unchanged policy. Compare the next CZK 1,000 in gross pay and separately a change in employer labour cost. Include part-time work, combined jobs, single parents, self-employment with actual expenses and workers near the minimum health base. Show who finances replacement transfers and how contributions count towards entitlements. Test work expenses, care, rent support, housing tenure, municipal finance, arrears and benefit withdrawal. Check Dutch labour credit taper and benefit interactions at the corresponding points. Use a separate Singapore earnings example where payments and CPF contributions can be reconciled.

## Reproduction

The eight checked inputs, locators, fetch URLs and digests are in reviewed.csv. The discovery list also includes failed requests. The downloaded English Netherlands report was linked as the main document on the country page. The first translation URL returned no usable report. The CPF short link also failed. Download only needed sources into a separate cache using the key and URL format of tools/collect.py. Run python3 tools/tax_review.py with pdftotext installed. It checks hashes, reads the paired rows from each PDF and compares all ten duplicated EU observations. The two source histories reside in the same 2026 vintage.

## Second pass, 30 December 2026

### A discontinuity that can be falsified

Take a qualifying, non-vulnerable worker living alone in a rented dwelling. Use the monthly averages for the income reference period. Hold the October to December 2026 schedule fixed. In the portion with net income Y over 11,000, no other income and ordinary energy allowance, housing need is positive when capped eligible rent R exceeds 0.4Y − 3,400. The potential working component is positive up to 6,160 / 0.30. In between, losing housing can take away the entire working component under §40(1) even with no change in activity, assets or household composition. For the test pair Y = 19,011 and 19,305, the relevant interval for R is (4,204.40, 4,322]. The example deliberately places R at 4,250. We have no frequency estimate for a qualifying separate let at that cost. Do not assign a shared room or an entire district to this case.

Start with a synthetic reproduction by Úřad práce. Request aggregated counts near the boundary and in a comparison band. Count zero awards, rejected and closed cases, other eligibility failures and missing costs. A sample of recipients alone loses precisely the cases of interest. For a cost estimate of paying §41 without the last condition of §40(1), screen eligible non-applicants too. Separate changes caused by wages from moves or a partner entering work. Keep records with the lawful controller. Suppress small cells. Confirm version, timing and household status before discussing amendments.

### Legal reading and outstanding checks

The direct e-Sbírka path did not give a usable consolidation. The register identifies the alternative texts, including 151/2025 via Práce a mzda. Read the amending text in PWSAM3, Art III point 1 and Arts IV–VI, alongside the old text. The relevant provisions take effect on 1 October 2026 ahead of other parts. A lone parent of a 14-year-old qualifies under the changed age condition. A lone parent of a dependent student aged 16 needs another ground. We treat §32(3) as applying 1.4 to the two-person amount in (2), although its cross-reference reads (1). Seek the ministry’s interpretation. The single example is unaffected. No ministry calculator output or administrative decision is claimed. Consult the promulgated version, current minima, rents and guidance before use. Q4 values must expire.

Court-ordered maintenance of CZK 2,500 is paid for the relevant months from outside the household. §4 counts it and §40 excludes it from earned income. The simulated refundable payment counted as additional earned income is one possible legislative choice. In the alternative it is disregarded entirely. Neither is enacted by this exercise. Earnings below the full-time minimum assume a lawful short schedule, full month and compliance with the hourly rate. Short hours alone do not waive the minimum health base. No credit for the existing employer discount is taken.

### Check the tables

Obtain the reviewed input files by key from evidence/sources.csv and check digests before using them. Files in this folder ending in .txt include discovery leads, duplicates and failed requests. Only use the reviewed keys. The ministry PDF PWLH and the Sagit notice TXCZBD give the same 770 amounts. Tables A11 and A25 agree with their rendered PDFs to publication precision. In the cost sensitivity, the bottom band starts at zero as a conservative bound. The upper open band is above all qualifying earnings. Each closed band uses its printed integer endpoints scaled for the pay shock, with internal turning points included. The midpoint is a scenario, with no density assumption supported by the tables.

Run python3 tools/pay.py with the originals in .cache. Run PYTHONPATH=tools python3 -c "from check_pay import validate; from roads import read; validate(read,True)" for an independent rational arithmetic check and PDF comparisons. Pass False to verify without the originals. The Dutch and Singapore amounts are point examples. Singapore CPF sources for a detailed Workfare payment function remained inaccessible. The Ministry of Finance budget annex supports eligibility parameters and maxima only. No person-level inputs were used.

## Third pass, distribution and withdrawal

Extending the CZK 600 plateau from 26,000 to 30,000 and moving the endpoint from 38,000 to 54,000 cuts the withdrawal per additional thousand from 50 to 25. The 2025 band-midpoint cost rises from CZK 5.776 billion to 11.669 billion. Repeating the extended option at half the maximum costs 5.835 billion and halves relief at the minimum wage. For comparable expenditure the draft prefers the more concentrated payment. The protected parent gains 79 from an additional thousand under that proposal, so extra expenses remain important. Require the distribution of gains after care and travel before supporting a specific rate.

The chart uses changes from the baseline of 22,400 with fixed nominal costs of 4,250 plus energy. It plots only tested points. The very different gains for a raise of 200 or 1,000 are a consequence of losing the same 503 at different wage increases. No linear interpolation across the threshold is intended.
