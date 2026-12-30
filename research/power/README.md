# How much relief reaches a resident or a plant?

## Initial decisions · 30 December 2026

1. Test the story that Czech electricity is more expensive because the energy itself costs more. Use Eurostat bands before all taxes and after all taxes for households. For non-households exclude VAT and other recoverable charges. Separate annual price components from half-year prices. Keep national currency, euros and purchasing power standards apart.
2. Ask what happens to housing support after a retrofit. The Czech enactment distinguishes actual spending and a flat allowance. Compare this with the annual reduction per Dutch connection and quarterly Singapore utilities credits. Inspect Czech amendments, settlement timing and scope before valuing a change. Check whether electricity is even the main heating fuel. Treat aid reaching a utility account separately from an unrestricted payment.
3. Separate annual gross generation, hourly needs, local capacity and investment. Compare the 2025 Czech regulator and Eurostat totals. Seek the operator's evaluation of a particular retirement. Preserve differences between physical flows, commercial trades and loss-of-load estimates. Test a new industrial load against a location, hours and a named party bearing interruption risk.
4. Check support already open to industry. Verify project eligibility, deadlines, additionality and operating costs before advocating another subsidy. A company can buy less power and still increase its peak, or use more electricity while cutting fossil heat.

### Early challenges

In the 2,500–4,999 kWh band for 2025 the Czech energy and supply component exceeds the Dutch by €2.70/MWh, networks cost €18.80/MWh less, and the difference in taxes and levies is €93.20/MWh. The Dutch environmental component is negative. The Dutch tax service lists an annual reduction of €524.95 in 2025. Do not double count allowances, multiply a band mean by national connections, or infer a marginal tariff from average charges.

In 2026 H1 the direction of the total household difference changes between bands. The non-household difference changes in the other direction. Who wins depends on size and period. The most recent annual Singapore generation input row carries a mid-year warning. Use full 2024 for any comparable annual input calculation. SP's rolling tariff workbook already includes 2027. Restrict tariff checks to months observed by the cut-off.

### Discovery log

The text files here track searches, including failed URLs. They are neither citations nor the download list for reproducing the edition. EMA's pages did not yield article text. Use SingStat tables attributed to EMA and SP, and the government benefit schedule. The CBS StatLine older OData endpoint did not return the table. Use the Dutch tax office tables for the credit and CBS for price definitions. Access to the operative Czech electronic statute remains a legal review item. Public acts and amending acts can narrow the question. Use only material through 30 December 2026.

## Data pass · 30 December 2026

**Power prices and volumes.** power.py reads four Eurostat price sets and two volume files, two Dutch tax tables, SingStat and SP tariffs, U-Save and the Czech ERÚ workbooks. Preserve original product codes. KWH_LE15000 in the annual household file has a source label of 15,000 and over. The code differs from KWH_GE15000 in the half-year file. Quote no comparison against an empty Czech top industrial band. A national energy balance, an operator tariff table and a census of regulatory reports do not measure identical populations.

**An uncomfortable benefit interaction.** The 151/2025 text, particularly §§2–3, 23, 26, 32–34 and 44, supports an illustrative offset calculation for a current recipient. In the actual-cost branch, where the housing component remains positive and neither observation hits the cap, falling metered expenditure can reduce the housing component by the full fall. Account for advances and reimbursements in their reference period. Test only cases away from the boundary. An observed annual benefit decision requires current parameters, household circumstances and the full benefit formula.

**Efficiency call.** The revised call 01_24_049 has a 31 October 2026 physical completion date. The v10 general rules in the archived ZIP, §9.9, and the special rules, §5.3, make the grant file critical. Later planned dates are possible. There are 2,978 project-month records. In December 557 source rows collapse to 479 project numbers. Seventy have a plan after the call date. Of these, 42 move across the date during observation. The rest were later when first seen. Never name recipients as delinquent from these data. Two superficially equal counts of 204 refer to different groups. Nine records have positive or nonblank EU amounts in claims and no actual end field. Nine end fields have no associated EU claim amount. Check interim claims, cancellations and timing. None of the finance columns measures energy saved.

**Document cut-over.** The API site links to a ZIP of rules until 31 December and separately to a PDF for 1 January. Read the internal title rather than the filename, which still says version 10 for the latter. The cover actually says version 11 and names a different ministry. Verify statutory handover before assigning a new case to a named minister. Do not silently apply new versions to grants already awarded.
