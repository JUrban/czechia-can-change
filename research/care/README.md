# From the third birthday to an actual day of care

First pass on 30 December 2026 after edition 0.13.0. These working notes identify the policy decision for the next paper. See first-inputs.csv for retrieved sources. The discovery file also contains leads and failed downloads. Reproduce the 72 rows of formal.csv with python3 tools/care_first.py after populating the cache. The script checks source hashes, dimension order, status fields and the sums of the three duration bands.

## The gap is concentrated in early access

Eurostat ilc_caindformal, 16 December release. Use the same year, age group and duration for both countries. Add the positive duration groups, keeping reported precision. Rounded bands can sum to 99.9 or 100.1. The 2025 under-three results match Commission RVRPT printed p. 113 and TXNLEN printed p. 104. Percentages use all children in the specified age range as denominator.

|2025|CZ|NL|EU-27|
|---|---:|---:|---:|
|Under three, 1–29 hours|5.8|55.9|14.4|
|Under three, at least 30 hours|2.1|10.6|26.1|
|Under three, any formal care or education|7.9|66.5|40.5|
|From age three to minimum compulsory school age, any|85.1|95.8|90.2|
|Same older group, at least 30 hours|54.7|35.2|57.2|

Of the 58.6 point under-three gap between the Netherlands and Czechia, 50.1 points come from the shorter band. Dutch participation at 30 hours or more is itself below the EU figure. For the older group Czechia has the higher long-hours share. Ages of school entry differ. None of these bands establishes which days or hours a place covers, preferences, unmet demand, participation effects or quality. Check the Dutch fall in any under-three use from 78.9% in 2024 against national statistical reports and sampling information before interpreting change. The Eurostat file returned no flags. Do not equate Singapore enrolment counts to these survey shares.

## The date in a municipal notice can matter more than a new subsidy

The Czech ministry page KICZOA gives 15 March to 15 April and later mentions May in an example for 2026. Use §34(2) of Act 561/2004 in KICZED and the ministry method KICZMD pp. 8 and 27. The school director and founder set the local date in the March–April window. An application outside the regular enrolment process can matter for the obligation in §13b of Act 247/2014. The table on p. 8 places children born 1 September 2024 through 31 August 2025 in the 2027 enrolment cohort for this purpose. Recheck operative law and local notice before publication.

A parent whose timely application to the catchment kindergarten fails has 30 days from delivery of the rejection to apply to the municipality. The municipality decides the form of fulfilment at least 60 days before the obligation arises. The statute requires qualifying residence, evidence of immunisation, immunity or contraindication, and a qualifying parental status. This can include registered jobseekers and some carers. Map the evidence deadline, consent, loss of eligibility and remedies separately. An ordinary appeal against the choice of fulfilment is excluded by §13b(4). The school admission decision is a different decision.

A town can arrange a qualifying place or reimburse documented eligible expenditure within the limit. The calculation in §20a(2) floors four times the monthly minimum divided by 261, yielding CZK 343 in 2026, confirmed on p. 12 of KICZMD. Do not merge this with a provider subsidy. The ministry's 2026 daily operating norms in KICZDN are 601.15 per occupied younger place and 353.62 for older children in ordinary groups and 282.89 in neighbourhood groups for either age. Separate food norms. Check occupancy, part-days and payment timing against both workbooks. A parent reimbursed in arrears may need cash up front and still lack a journey compatible with a shift.

## Two useful tests overseas

- **Netherlands.** In KINL26, 96% for the first child through €56,412 of assessment income and a day-care hourly cap of €11.23. Suppose an eligible household with €50,000 income pays for 100 hours at €12.50. Before settlement rounding the allowance is €1,078.08 and the parent pays €171.92. €127 of the bill sits above the cap. KINL27 sets €11.60 and the first child 96% band through €71,903. With other assumptions unchanged the parent would pay €136.40. KINLP on 16 December describes a bill presented for a 2029 change. Do not treat the proposal as the applicable rate or as a completed reform.
- **Singapore.** The ECDA overview KISGICD says payment goes to the preschool, with at least one day of attendance in the month. Its example of an eligible citizen child with a working mother, household income at most S$3,000 and full-day childcare at S$740 gives S$737 in subsidy, leaving the minimum S$3. Separate infant care, the means test, non-working applicant rules and January changes. KISGP describes a time-limited infant childminding pilot through December 2027. Half-day and full-day blocks of five and ten hours cost S$16.50 and S$33 before GST, subject to eligibility. Supervisory requirements and access matter. No outcome evaluation has yet been confirmed.

## Decision to test

Provide a usable offer alongside the formal decision. Compare contracting flexible hours, extending an existing group, offering a nearby place with consent and reimbursing care the family procures. Measure days from the third birthday without usable care, advance cash, commute plus shift coverage, continuity, staffing and missed applications. Distinguish lack of a legal claim from unmet need. The proposal must address staff safety, quality and stability for children alongside parental employment. Check whether enough regular enrolments can finance reliable availability for the first and last hours of the day.
