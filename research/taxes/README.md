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
