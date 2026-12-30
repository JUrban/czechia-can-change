# Municipal waste, treatment and packaging · review opened 30 December 2026

These are research notes for the next edition. The published v0.10.0 remains the checked water and sewer edition. Use reviewed.csv for the first twelve source URLs and hashes. The text files log discovery requests, some unsuccessful. To reconstruct this extract from the original vintage, feed the key and URL fields of reviewed.csv as space-separated pairs to tools/collect.py, compare SHA-256 values and run python3 tools/materials.py. Changed downloads require reassessment.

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

Next obtain comparable local budgets, actual weights and fee exemptions. Check the household residual waste incentive, the payment received by the town for sorted material, the contractor’s quality deduction and the cost of fly-tipping complaints together. Distinguish the share set out separately from the share ultimately recycled.
