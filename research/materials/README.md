# Municipal waste, treatment and packaging · review opened 30 December 2026

These notes accompany working edition 0.11.0. Use evidence/sources.csv for the reviewed register and evidence/reviewed-inputs.txt for retrieval. The text files in this directory are discovery lists and include unsuccessful requests. The initial reviewed.csv covers the first twelve international sources. Later iterations include city accounts, study terms, treatment and legislative evidence. Restore the matching cache before running tools/materials.py, tools/refuse.py and tools/waste_stats.py. Compare hashes and check changed downloads before using a new vintage.

## A smaller difference than the rate suggests

Eurostat MAEU, env_wasmun, 15 October 2026. Compare waste management operations in 2024 on a municipal definition. Preserve flags. Czech generation has a break in 2017, and the 2021–22 Dutch generation estimates have a provisional flag. MAEUN explains the change of definition, recycling and energy recovery. The table uses kg per resident, rounded at source.

|Operation|Czechia|Netherlands|Czechia less Netherlands|
|---|---:|---:|---:|
|Generated|584|473|111|
|Material recycling|180|130|50|
|Composting and digestion|79|144|−65|
|Total recycling|259|274|−15|
|Energy recovery|79|187|−108|
|Incineration without recovery|0|5|−5|
|Landfill and other disposal|244|7|237|

The CEI_WM011 rates in MAEUC are 44.4% and 58.0%. The numerator difference of 15 kg is much smaller than the 111 kg generation difference. Most of the Dutch advantage in this rate calculation reflects the denominator. A 15 kg change in the Czech numerator with generation held at 584 would move the rate by about 2.6 percentage points. For a service plan, ask which food and garden materials are captured, how much is rejected, whether home composting is counted, and whether the same commercial premises enter both statistics. A large fraction of the disposal difference accompanies greater Dutch energy recovery. Check imports, contracts and spare capacity before proposing any plant. Report 582 kg of Czech treatment separately from 584 generated. Find the scope of the difference before allocating it.

EEA MAEZ p. 3 and MAEN p. 4 distinguish these voluntary comparisons from EU target reporting. Never infer a legal breach from the 2024 voluntary indicator. Pages 7 of the two March 2025 profiles give historical estimates of pay-as-you-throw coverage. About 20% of Czech people and 41% of Dutch households use different denominators. Dutch coverage of bio-waste collection was around 90% of households. Test service access and contamination in flats before considering variable charges. Obtain the actual fee rules for at least one Czech and one Dutch council. Recheck all provisions against current law.

## What counts as recycling in Singapore

MANEA distinguishes domestic waste from other generation. It includes trade premises such as schools, hawker centres and places of worship in the domestic group. The domestic rate for 2025 is 11%. Its 0.83 kg per person per day is a rounded domestic intensity. Do not compare it as a household-only series with the broader European municipal series.

MAS2 (SingStat M891371, updated 21 July 2026) and MANED (NEA annex, first two yearly tables) agree on the following figures, displayed in thousand tonnes.

|Series|2024|2025|Change|
|---|---:|---:|---:|
|All waste generated|6,658|7,015|357|
|All waste recycled|3,326|3,657|331|
|Construction and demolition generated|708|1,150|442|
|Construction and demolition recycled|706|1,144|438|
|Other generation|5,950|5,865|−85|
|Other recycling|2,620|2,513|−107|

The headline rate rose from 50% to 52%. Excluding construction and demolition, it fell from 44.03% to 42.85% on the rounded tonnages. Note the NEA web prose characterising the overall rate as stable. A change of composition can dominate the aggregate. Excluding construction still leaves industrial waste. NEA includes 342,000 tonnes of wood and horticultural material used as fuel in 2025 recycling and 392,000 in 2024. The Eurostat definition excludes energy recovery and conversion to fuels. Simply subtracting these tonnages would leave other coverage differences unresolved. Series 4.14 lacks a rate after 2021. Retain the gap.

## Packaging and implementation

MAEUPR and MAEUP, 10 November 2026, RT_TGT2025 convention in reporting year 2024. All Czech rates below are provisional. Total packaging recycling is 77.5% in Czechia against 75.4% in the Netherlands. Plastics are 53.7% and 48.6% but aluminium is 26.6% and 83.9%. Verify classification and treatment, especially metals recovered from ash. The provisional Czech aluminium quantities show 7,607 tonnes recycled out of 28,649 waste generated. The 38,481 tonnes of packaging first placed on the market are a separate quantity. MAEZ p. 8 reports postponement of Czech aluminium targets. Verify the legal record before setting a date. Its expectation of a Czech deposit system by 2026 requires new evidence.

MANB documents a Singapore 10-cent deposit, transition from April to September 2026, and the requirement from October for regulated beverages to have the mark. Test eligibility, return access, machine downtime and refunds before drawing lessons. MANS gives household charges effective July 2024. Seek current notices and separate contracted collection, treatment and disposal. A fee alone cannot establish service costs.

## Checks in the working extract

The four European series have 5,833 numeric observations. Another 1,211 positions in the packaging file carry a status without a numeric observation, including 1,122 marked m. We preserve those rows with blank values. Offset is the zero-based coordinate in the source dataset. The packaging rate series agrees with the matching treatment series across 179 available rate entries. The script checks tonnes versus rates and treatment components for Czechia and the Netherlands over 2018–24, allowing for rounding. The 1,556 Singapore records preserve series identifiers as text. Never read 1.10 as 1.1.

The first review called for local budgets, weights and fee exemptions. Check the household residual waste incentive, the payment received by the town for sorted material, the contractor’s quality deduction and the cost of fly-tipping complaints together. Distinguish the share set out separately from the share ultimately recycled.
## Municipal checks · 30 December 2026

**Ostrava.** We extracted the same 13-table layout for each reporting year on MAOO1. The annual extract distinguishes the two presentations of receipts, the arithmetic sum of the detailed items and the result on line 1345 of the city’s year-end account. That line is broader in name and rounded to thousands. In 2024 the summary gives CZK 156,071,158 of resident payments, the detail CZK 136,071,158 and item 1345 CZK 156,093,000. The sum of detailed items is CZK 20 million below the printed total. The CZK 399,000 between the two printed totals matches the textile and oil items. These checks favour the higher summary fee figure. We do not change any field. Seek the underlying return and the cutoff for the municipal fund. The 2023 bulky-waste line is also inconsistent, and the 2025 mixed-waste tonnage differs between production and disposal entries. Differences in scope are possible.

**Sorting plants.** The Dutch observation files are version 4 OData responses from CBS for 83452NED and 86053NED, retrieved by annual period. The last three years are still provisional. Keep the two units separate. We use the second table’s absolute mass series and classify codes with the CBS groups. An explicit impossible value or a missing observation stays blank. For 2023 the unknown fraction is absent numerically, so no complete 17-code record enters the exhibit. Condition on positive input because a set of zeros cannot have a yield. A difference of more than one tonne between inputs and outputs triggers a separate review. This is a working tolerance. Shared processors can allocate a plant's results across several councils. Equal identifiers preserve places only. Contracts and reporting boundaries may change.

For 170 matched reporting municipalities within the tolerance in 2024 and 2025, recovered mass rose by 94,981.5 tonnes. Material of unknown composition rose by 94,692.2 tonnes. Subtracting that category from the numerator reverses the direction of the apparent recovery rate. Neither statistic measures the downstream recycling yield. The narrower test also requires positive reported residue for burning and no unknown fraction in either year. The remaining 74 councils may be selected on treatment technology. Show all the tests.

**Study offer.** MAXIC sections D–M and MAXIA articles III–IV govern the EKO-KOM study example. The signed study contract must already exist when submitting. MAXIX has 6,258 populated lookup rows but four zero-population entries share the same identifier. Keep the other 6,254 for the online illustration. A match proves neither eligibility nor an allocation. C11 returns the unrounded lower amount. Section E.3 requires the request in whole CZK rounded up. Show both figures and verify the submitted form against the final call. Include the effect of VAT status as set out in the call and separate settlement from the initial request.

**Next steps.** The public compensation schedule covers the eligible packaging component under a contract. Verify the actual collection method, reporting population, weight, handover route and treatment records before using a rate. Check municipal authorisation before responding to an offer. Distinguish gross cost recovery from savings in an avoidable expenditure line.
## Food and deposit cross-checks

MAEF has 180 populated cells and 46 flags. Dutch food service and distribution in 2024 carry a definition flag. The Czech sector tonnages sum exactly to the published total of 1,103,901. The rounded whole kg per head sum to 102 against a reported 101. Do not repair the published total or assign the residual to households. The Netherlands reports a lower household measure and a higher all-sector measure. Retain both.

MAMML pp. 18–20. We transcribed the table on slide 20, independently checked the printed amounts per person against both underlying columns and compared the values to the chart on slide 19. Across the 19 towns, using the unrounded ratios gives CZK 39.33 for an equal-town mean and CZK 41.00 when weighting by scenario population. The median rounds to CZK 38. Without Kvilda (139 residents in the scenario) the equal-town mean falls to CZK 37.55. This sensitivity describes a selected group only. Neither average identifies a national effect. Use contemporary tonnages, eligibility, the status of the proposal and actual route and contract terms in a budget decision.

The 2025 Czech municipal example uses the reported waste lists in MAMT pp. 10–11. The household direct delivery input is optional, restricted to documented eligible categories, and must be internally consistent across the two sides. With 40 sorted tonnes in 50 documented and 50 community compost tonnes, the example gives (530 + 40 + 50) / (1,000 + 50 + 50). To achieve 60% with the same denominator requires moving 40 existing tonnes. Additional qualifying mass increases both sides, so the gap is 40 / (1 − 0.60) = 100 tonnes. It would be perverse to encourage waste to improve a ratio.
## Revision after checking the parliamentary record

Print 818 in the ninth term had its first reading interrupted. We then searched the Chamber's tenth-term index for amendments naming Act 477/2001 and checked the two dockets 73 and 193, each proposed for the 41st sitting beginning 12 January 2027. Read the underlying texts, cabinet positions, Parliamentary Institute opinions and the September committee recommendation on 193. This is a dated observation. A sitting proposal may change. Recheck other legislation, promulgation, amendments and the adopted order before use. The search cannot exclude indirect amendments in differently titled bills.

**Print 73/0**. Annex 7 has 82% rows for 2027 and 87% for 2028. The explanatory notes to article VI describe launch on 1 January 2028. Ask the drafter to specify which pre-launch obligor, market cohort and reporting route would apply in 2027. Read both versions of §29j, including the switch of letters for the local fallback in item 45. It is conditional on a municipality over 300 inhabitants expressing interest and lacking a retailer point. Applied only as a screen to the separate MAXIX study list, 2,185 municipalities with 378,194 residents sit at or below 300, including five exactly at 300. No inference about actual access or final statutory population vintage follows. Check off-season and peak access, walkable route and a non-digital refund.

**Cash reconciliation.** The memorandum's first example (CZK 4 per unit, 80% returned, CZK 2 billion unclaimed) implies 2.5 billion paid units if 80% of deposits by count come back. Its 15% illustration yields CZK 300 million before adjustments. The target uses mass. A gap against the target introduces a state budget transfer before the municipal split. The municipal transfer interacts with cleanup reimbursement. Keep unit and mass measures separate and do not deduct a shortfall inventing a conversion. The 18 scenarios hold units fixed across six refund rates and three prices. Scope and timing differ from the earlier 19-town ministry exercise.

**Print 193/0**. The first-reading referral and approval recommendation leave the proportionality and competition questions open. Check the treatment of a holding of exactly 3%, the attribution of concert parties and equal voting under the exception. An expert conclusion on compatibility is an input to scrutiny. Neither a cabinet opinion nor committee support enacts a text.

The Commission's August 2026 FAQ, section XX, is the interpretive source for the separate Article 50 thresholds and exemptions here. Direct EUR-Lex retrieval returned challenge responses. We do not represent the FAQ as an authenticated consolidated text. Have counsel check notifications, scope, effective dates and implementing measures before deciding whether a particular format qualifies. The project keeps legislative research separate from procedural advice to applicants.
