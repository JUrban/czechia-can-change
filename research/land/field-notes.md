# Which hectare, which harvest, which invoice?

Second working note, 30 December 2026. Related [first review](README.md) on FY2025 performance reports, holdings and bird indicators. This is a new set of comparisons using claim-year rules, statistical observations and synthetic invoices. Archived identifiers, original fetch URLs and checksums are listed in [field-sources.csv](field-sources.csv). Use columns one and three as a space-separated download list for tools/collect.py, compare the digests and run `python3 tools/farm_offers.py`. Do not send individual applications or invoices. Check final operative rules before advising a claimant.

## At five hectares a cost above CZK 5,530.44 can change the choice

Czech Agriculture Ministry, AGCAP26, table Sazby přímých plateb pro rok 2026, released 2 October. AGM26, printed pp. 24 and 62–63. Assume a registered active farmer with the full area eligible, all relevant declarations and land-use conditions met, no sanctions, no other awards and no differences in land quality. A formula comparison cannot reconstruct the decision at the time of application, before rates were known.

- Basic payment CZK 1,631.69 per eligible hectare plus 3,426.29 on up to 150 hectares. A larger holding can receive this top-up too. Use the same unit of claim and examine the rules against artificial divisions. The 119.48 ha reference for a prior year's distribution indicator is unrelated.
- The alternative small-farm payment is 6,873.79 on the first four hectares at most. Total land managed at application cannot exceed ten hectares. This choice replaces the other direct payments, including the general eco payment. Keep the distinction between **managed** and **eligible** land. In this example they coincide.
- At five hectares the pair is CZK 25,289.90. The small-farm alternative is 27,495.16. Including a fully eligible ordinary whole-farm eco payment at 1,547.14/ha raises the mainstream scenario to 33,025.60. Its advantage of 5,530.44 over the simpler alternative vanishes if additional work, forgone output and risk together cost more. The model omits benefits of the practices themselves and is not a forecast of take-up.
- At 5.43 ha the small-farm alternative is ahead of the pair by CZK 30.33. At 5.44 ha the pair leads by 20.25. With the extra eco payment the corresponding change of order occurs between 4.16 and 4.17. Neither boundary is a statutory area threshold.

In [area-offers.csv](area-offers.csv) the Dutch pair uses RVO AGNT26, final rates checked on the page on 18 December. EUR 171.70 per eligible hectare and 55.41 on the first 40 hectares. Record the separate 8.16 reserve rate independently. Do not silently roll this extraordinary support into a recurring base. At 500 ha the Czech pair per hectare is 52.6% of the rate at 20 ha, the Dutch pair about 77.6%. A comparison of the slopes avoids a false currency conversion and says nothing about rent pass-through. In 2027 RVO advertises a base of at least EUR 145 and a top-up rate to be set later. The EUR 500 gross minimum across relevant payments and other conditions still matter (AGNB27). All tabulated examples start at four hectares.

**What to investigate.** Obtain a tabulation by managed and eligible hectares, tenure, contract renewal year, input purchase and incremental compliance hours. Compare predicted and actual take-up at small sizes. Before changing the top-up, test whether rents absorb part of it and compare with paying for specific measured services. A flat annual record cost bears differently on four hectares and four hundred.

## A better harvest can move the farm outside the test

AGMFERT pp. 2–5 describes a **proposed** change from a 30% to a 20% threshold on the fall in nitrogen removed by each crop, relative to reference yields. The published illustration assumes unavoidable documented loss, no change in inputs, 60 ha wheat and 40 ha barley. It leaves the ceiling of 60 kg N/ha of arable land unchanged. The assessment subtracts the full eligible loss, not only the amount above the threshold. Compare the earlier guidance AGMPHOS and obtain final legal text and applicable dates. This exercise examines one condition only.

|Wheat tonnes/ha|Raw balance kg/ha|Deduction on 100 ha, kg at proposed threshold|Assessed kg/ha|
|---|---:|---:|---:|
|5.00|74.18|2,448.0|49.70|
|5.60|66.84|1,713.6|49.70|
|5.61|66.72|0|66.72|
|6.20|59.50|0|59.50|

The first row replicates the ministry case. Others change wheat yield only. The reference is 7.00 t/ha at 20.4 kg N/t. Barley yields 5.4 against 6.0 at 15.1 kg N/t. Its ten per cent decline does not qualify under either test. Use 16,800 kg input and unrounded crop totals. A move from 5.60 to 5.61 slightly improves the unadjusted balance but removes the whole deduction. [Replicate both thresholds](drought.csv). The raw balance is an accounting measure of pressure. Neither balance measures nitrate reaching a well.

**Proposal to test before rulemaking.** MZe and SZIF should publish the raw and assessed quantities separately in aggregates. In anonymised historical records compare the full deduction with a taper for documented losses in a narrow band. Show winners and losers, appeal rates, audit cost and total payout on unchanged records. Preserve statutory water protection and test actual water outcomes independently. Changing a payment test cannot change the measured harvest.

The Dutch payment comparison is an analogy about thresholds. RVO's AGNLOOK gives the example of activity value EUR 95 per hectare paid at 60 under the old bands and 95 under the 2027 calculation. That is EUR 3,500 more for 100 hectares, all else equal. [Sensitivity table](eco-steps.csv). AGFRT retains a 200 maximum, environmental criteria for five goals, at least five points per hectare in total, checks and potential pro-rating against EUR 197 million. A continuous monetary scale can coexist with a hard eligibility threshold. The new schedule is no evidence of improved water quality.

## The supply share is specific to the denominator

ČSÚ 2025 release, AGCPRO2 table 3 AGSELF, rows 5–20 columns E–N. [160 product-years](supply.csv). AGCPRO3 defines the Czech ratio as domestic production per resident divided by domestic consumption per resident. It distinguishes its methodology from the ministry’s basic commodity measure. In 2025 milk equivalents excluding butter stood at 115.37%, butter and spreads at 70.48%. Apples moved from 36.80% to 77.55% in a year. Pigmeat was 39.53% and tomatoes 21.20%. The table cannot identify available weeks of stocks, imported inputs, routes, prices, profitability or which households went without. Never sum or average the categories.

At a Czech ministry roundtable (AGVEG), growers raised purchase prices and uncertainty over orders. Verify with paired orders, cancellations, quantities accepted and invoices. Seek competing quotes for staggered delivery, smaller lots and qualified second suppliers, with objective service and safety requirements. A domestic-origin condition in public procurement would require separate EU and Czech legal analysis. Make no such recommendation on these data.

Singapore's voluntary Farm-to-Table recognition for hospitality businesses uses **procurement value** within categories (AGSFT, AGFTIMG). Its spreadsheet AGFTX asks separately about value and volume, including counts for eggs. One month of invoices dated within six months can support an application. Continuing sourcing and possible audit are separate. In a [100 kg example](orders.csv) imported produce costs S$1/kg. Ten kilograms from local farms at S$2/kg represent 18.18% of the bill. Twenty kilograms at S$0.50 represent just 11.11%. The first passes the 15% value test and the second falls short despite twice the quantity. No inference about actual awardees or compliance with other conditions.

Singapore's May land release (AGSL) gives a different illustration of timing. For new eligible tenders the completion period goes from three to five years and the production target deadline from five to eight. There is also a route subject to approval for substitution of key food types by tonnage. Land awarded, output promised, food delivered and nutritional equivalence require separate evidence. Next trace actual awards and production, compare counterfactual imports and examine Czech tenancy, erosion and habitat rules. Use the landscape guide AGMFIELD to distinguish creating a new feature from maintaining an existing one. Verify the registration conditions for each and compare what is actually maintained after payment.
