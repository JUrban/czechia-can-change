# Who benefits from farm payments? First review · 30 December 2026

Working material following the municipal services edition. These extracts precede publication review. Source pointers and SHA-256 values are in reviewed.csv. The text files log discovery requests, some of which failed. Supply the key and URL columns from reviewed.csv to tools/collect.py in space-separated form, check the hashes and run python3 tools/farm_review.py from the repository root. Retain the codes as text. Use the original pages to check the four transcribed payments and the ratio components. The Dutch file has an unreliable text layer. Render pages 37–38 and 49–50 and rotate the landscape tables clockwise.

## Why a Dutch payment rule could work differently here

Eurostat EF_LUS_MAIN, 17 December 2026 release, 2023 observations (AGE00). Among holdings reported against utilised agricultural area, 5,650 of 33,170 Czech holdings have at least 100 hectares. Those holdings farm 2,991,780 of 3,521,210 hectares (84.96%). For the Netherlands the matching numbers are 3,300 of 50,560 holdings and 522,320 of 1,806,130 hectares (28.92%). Use the UAA category throughout. A holding is a production unit. These observations cannot establish beneficial ownership, parcel shape, field size or whether payments were received. Data are rounded. The 2023 EU aggregate is blank in this release.

Read the annual performance reports through the Commission's country pages AGCP and AGNP. R.6 compares the average direct payment per hectare for supported farms below national average size with the amount per hectare among all supported farms. A value of 100 would indicate equal per-hectare payments under the stated definition. It says nothing directly about total support per holding or income.

|FY 2025|Planned R.6|Realised R.6|Gap in percentage points|Below average size, EUR/ha|All, EUR/ha|
|---|---:|---:|---:|---:|---:|
|Czechia, AGCRF pp. 29–30|142.58|139.86|−2.72|326.17|233.22|
|Netherlands, AGNR25 pp. 37–38|104.36|101.35|−3.01|317.67|313.45|

Two corrections to a superficial reading follow.

1. Czech narrative pp. 13–14 puts the average size threshold at 119.48 ha. It gives CZK 8,260.95 and 5,905.88, translated as EUR 353.94 and 253.04. Those euro fields yield 139.88% rounded, as on the annotation on p. 29, compared with the p. 14 narrative's 139.86%. The p. 30 table components reproduce the main reported 139.86%. The differences in the underlying euro amounts are much larger than rounding. Ask MZe and SZIF for the cohort, numerator, eligible areas, reporting cutoff and exchange rate behind both presentations. Retain both. The provisional comparison above uses only the result table. Do not equate the R.6 threshold with the rule for the first hectares or a simple average of Eurostat observations.
2. The Dutch commentary on p. 37 reports that larger enterprises participated in the eco-scheme more often than expected and obtained higher awards on average. This largely offset the per-hectare support intended for smaller farms. It is the administration's explanation. No causal effect has yet been estimated. Ask for the joint distribution of size, tenancy, production type, environmental points, award and actual environmental result. Limit comparison to equal eligibility where appropriate. Larger farms may have opportunities to supply public benefits that are unevenly distributed geographically.

## What was paid per recorded hectare

The Czech tables on pp. 39–40 and Dutch tables on pp. 49–50 separate basic income support (BISS) and complementary redistributive income support (CRISS). Gross expenditure divided by recorded output reproduces every published unit amount in income.csv to two decimals.

|FY 2025|Basic EUR/ha|Redistributive EUR/ha|Basic gross EUR m|Redistributive gross EUR m|
|---|---:|---:|---:|---:|
|Czechia|72.19|142.94|253.95|188.02|
|Netherlands|200.52|53.03|362.10|57.97|

Do not add hectares across instruments. The same field can support more than one payment. Fiscal year differs from claim year. For instance, the Czech fiscal-year amount includes 2023 and 2024 claims, with the 2024 claim rates reported as EUR 72.18 and 142.93. Verify annual rules, thresholds, final rates, small-farmer alternatives and actual application costs before modelling household effects. Include a tenant whose rent can rise when support increases.

## Test the environmental claim independently

Gross nitrogen balances (AGE03, AEI_PR_GNB, kg N per hectare UAA) fell between 2022 and 2023 from 68.8 to 43.6 in Czechia, and 163.8 to 136.8 in the Netherlands. Czech inputs fell from 161.7 to 135.6 and outputs from 92.9 to 92.1. Dutch inputs **rose** from 371.6 to 376.2 while outputs rose from 207.8 to 239.4. The same downward movement can reflect different mechanisms. Compare multi-year balances, rainfall, stock and yields before assigning credit. The records cover national pressure, with modelled flows such as manure (AGSN). They do not measure nitrate at a particular well. Dutch 2020 and 2021 nitrogen balances are absent from this extract. The script checks 62 complete nitrogen and phosphorus observations to a rounding tolerance of 0.2 kg/ha.

The common farmland bird series (AGE09) uses 2000 = 100. In the last shared year, 2022, Czechia was at 61.94 and the Netherlands at 60.40. In 2010 those levels were 83.39 and 67.50. The implied relative reductions over this period are about 26% and 11%. The country species sets need not coincide (AGBV). These are changes from national baselines, with no evidence here of a difference in absolute bird abundance. The 2022 observation predates payments under the new plans. Check alternative national series and field evidence before making policy inferences.

## Singapore's new denominator

SFA, Singapore Food Statistics 2025, AGSFO1 p. 12 figure 2.3 and AGS25 paragraphs 2–5. Local shares over 2023–25 are 8%, 8%, 8% for a specified fibre basket and 25%, 26%, 25% for protein. The fibre list covers fresh and chilled leafy and fruited vegetables, mushrooms and beansprouts. The protein list covers hen shell eggs plus live and chilled fish and crustaceans. MSE AGSG describes the 2035 aims of capacity for 20% and 30% respectively. Do not read a national dietary protein share or a target for total calories into these figures.

SFA describes imports above 90% and supply from over 180 countries and regions. That count alone reveals little about concentration in a staple. Czech crisis planners should identify a commodity, the primary suppliers, a qualified second route, lead time and the next constraint after disruption, such as a feed, labour or storage shortage. Compare with the cost and performance of local production and reserves. Seek public aggregate procurement and resilience evidence before recommending a spending change.

## Next checks

The [second note](field-notes.md) checks 2026 choices, drought, Dutch 2027 payment changes, Czech supply by product and a Singapore procurement example. Verify the effect on rents and succession, local food access, forestry and protected areas. Check survey breaks and other evidence on erosion.

## A decision for January 2027

[Komu patří mez?](mez.md) starts at two sites, one with a new windbreak and another where care resumed after long neglect. It follows the Czech application into the regional committee, the first invoice and the handover. The formal Czech call was still listed as in preparation when checked. Confirm its terms before acting. [The shed, the ditch and the rooftop](comparison.md) tests the proposed remedy against two Dutch decisions on tenant improvements, Dutch agricultural declarations, three Singapore parliamentary replies spanning five years and a new Singapore tender.

The 31 sources in [tenure.csv](tenure.csv) include three reused from the second note. Use the id and url columns in a space-separated file for `tools/collect.py`. Run `python3 research/land/check_tenure.py` from the repository root, adding `--raw` when the cache is present. LXS5 is an image annex linked from LXS1. Verify the transcription visually. The tests reproduce the fictional cases and points rule. Awards under the Czech call are still unknown. The digest of Dutch decisions uses unusual spacing. Verify the printed pages before quoting.

[Four Czech judgments](ve-sporu.md) test why a tenant lost despite the rent record, why a register mattered for one grant while a registration requirement failed in another, what the Commission had been told and when a future lease can already involve procurement. The decisions concern different years and schemes. The complete chapter register [readings.csv](readings.csv) adds the four records to tenure.csv. For statute references HCZOB, HCZKS and CZPROCED use the handbook register. Run `python3 research/land/check.py --raw` for both sets of checks.
