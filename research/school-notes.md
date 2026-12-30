# Where should the next academic place go?

Research in progress after edition 0.14.0, 30 December 2026. Working hypotheses for the school selection paper. No result here establishes the effect of selection or of a new subsidy.

## Two reasons to revisit chapter 14

OECD published PISA 2025 Volume I. See first-inputs.csv for exact sources and digests. EDP25 printed pp. 28, 31 and 38, Tables I.1, I.2 and I.6. Scale scores for 15-year-olds and percentages from reports as labelled. Check paired country notes EDP25CZ, EDP25NL and EDP25SG and the Netherlands section of the Reader’s Guide printed p. 17.

|System|Science|Reading|Maths|Computational problem solving|Low across all three core domains|Science gap|
|---|---:|---:|---:|---:|---:|---:|
|Czechia|490|468|477|517|15.4%|96|
|Netherlands*|485|441|483|506|21.3%|105|
|Singapore|560|535|563|563|6.8%|91|

- In Czechia OECD reports lower reading and mathematics than in 2022 and no statistically clear science change. Singapore has the same pattern of directions. In the Netherlands reading fell, while both other core-domain changes are uncertain. Use the published change estimates. Rounded means can give a different answer. Dutch exclusions reached 9.3%, school participation 66% before replacements and 88% after, and student response 78%. The OECD’s hypothetical bounds for student non-response after weighting extend to about 11 science points in either direction. That is larger than the five-point difference from Czechia. It is a sensitivity exercise, separate from sampling errors.
- The 2025 science difference between national top and bottom socioeconomic quarters cannot be compared directly with the earlier maths gap in the handbook. The report's estimates for Czech science show a 22-point narrowing since 2022. The bottom quarter estimate rose nine and the top fell thirteen. OECD marks the latter and the narrowing statistically significant. The increase at the bottom is uncertain. This short-run change can coexist with a stable science gap between 2015 and 2025, as reported in the Czech country note. Track progress for each initial attainment group. Group membership and test cohorts also change.
- The 2025 evidence permits a first look at AI in school. Students reporting at least weekly use to help learning numbered 46.5% in Czechia, 35.2% in the Netherlands and 65.6% in Singapore. Shares reporting they assessed the quality of AI chatbot information at least sometimes during lessons were 70.0%, 55.4% and 81.0%. The marginals cannot identify how many weekly users also assessed it in class, what students can verify, or their gains from use. Keep the student survey separate from research ecosystem measures.
- In pisa25.csv the high-performance field covers Level 5 or 6 in at least one core domain. Low across three means below Level 2 in each. The variance field measures the percentage of variation in science performance explained by the index of economic, social and cultural status. Resilience measures the fraction of the least advantaged quarter scoring in the top national science quarter. Changes are 2025 minus 2022, as printed. A one in each sig field marks a change printed in bold by the OECD. The extraction verifies the order of the values before reading the font.

## Czech admissions, two snapshots

The Cermat regional workbook EDCZAPPREG T1.1 uses 13 May. The first round results EDCZRES1 are dated 17 August. See the validity columns of EDCZRE and EDCZAG. Keep all forms and founders in the initial calculation. Restrict to comparable daytime study before interpreting placement of school leavers. The programme key is ID_SOF, with 6,368 unique rows across the full August file. Four routes account for 1,083 rows. Early routes have 273 eight-year and 71 six-year rows. The 446 four-year gymnasium rows include nine outside daytime form. Of 293 lyceum rows, five are outside daytime form.

|Route|Places|Applications|First choices|Admitted|Admitted on first choice|First choices above places in oversubscribed rows|Spare against first choices in other rows|
|---|---:|---:|---:|---:|---:|---:|---:|
|GY8, after grade 5|9,194|41,269|19,057|8,819|7,208|10,170|307|
|GY6, after grade 7|2,458|15,370|6,824|2,310|1,866|4,426|60|
|GY4, after grade 9|17,566|44,823|18,892|15,110|12,713|4,648|3,322|
|LYC, after grade 9|9,245|26,968|8,040|7,091|5,152|1,829|3,034|

Subtract places from first preferences within each programme. Sum positive and negative parts separately. Four-year programmes have 1,326 more first choices than places in aggregate. The separate shortfalls and surpluses are each much larger. Lyceums have enough places in aggregate against first choices but 1,829 first choices above local programme capacity. These are counts of choices. Places with few first choices also receive lower-priority applicants. Qualification, alternatives, travel and affordability constrain actual matches. Capacity minus admitted does not give usable places or autumn entrants. A national expansion target alone could add capacity in the wrong type or location.

### Unresolved reconciliation

1. May and August totals differ by two applications in GY8 and two in LYC. GY8 first preferences differ by one. Use the August numerator and denominator together.
2. Within each of the 1,083 rows the five priorities sum to the application total and the five accepted priorities sum to admissions. Adding admissions to the four published refusal categories overcounts applications by 61 in 27 rows. Do not treat those categories as an exhaustive partition until Cermat’s definitions and any subsequent revisions are checked. Inspect overlaps with waiver and appeal outcomes. The excess is 20, 5, 25 and 11 respectively in the order above. No allegation of wrongdoing is supported.
3. Some programmes record more admissions than declared places. The positive parts total ten for GY8, zero for GY6, 22 for GY4 and eight for LYC. Compare the capacity file and any subsequent authorisations, form changes and rounds before inferring why. A child moving to a later round may also appear in the earlier totals.
4. The schools-2026.csv columns after the three May measures refer to the August snapshot. Higher counts rejection due to acceptance at higher priority. Capacity refusals and conditions cover capacity and unmet admission conditions. Waived refers to surrendering admission. Inconsistent counts rows with the category discrepancy, extra sums the excess over the application total. The last two columns separate both directions of the difference between places and admissions.

## Next tests

- Compare first priority and admits by programme, municipality of the school, region and founder in both rounds. Separate gymnasium, lyceum, vocational pathways with and without a leaving exam and non-day study. Check school address versus pupil residence. Do not derive a pupil’s eventual placement from school-level counts. Find independent Czech research on selectivity, learning outcomes, peer composition and mobility.
- Examine Dutch rules for upward adjustment of school advice after the transition test, the requirement to explain exceptions, and the practical ability to move later. Match EDNLSA and EDNLTIM to the inspectorate report and progression data. For Singapore map posting and subsequent subject-level switches, reach among disadvantaged pupils, new qualification rules and early outcomes. Keep assignment to a school distinct from level in a subject.
- Test the policy alternatives of increasing early places, shifting expansion to age fifteen, offering subject-level options and making it possible to switch back. Price teacher hours, shared timetables, transport and minority-language access. Use existing law to identify the founder’s actual powers.

Run python3 tools/collect.py on each of the four acquisition lists in this folder and then python3 tools/school_first.py in the repository. Some discovery URLs fail or redirect. The hashed list identifies inputs for this first pass. The workbooks are opened read-only. Openpyxl may warn that rendering extensions cannot be saved. No workbook is rewritten. Additional source checks are due before these data enter the edition.

## Second pass for edition 0.15.0

### The apparent surplus in Prague

The 2026 day programme calculation changes the denominator in the first table. Restrict to form den, non-shortened study, excluding follow-on NAS programmes. Use the August result version for the preference and capacity counts together. The Prague rows relate to the location reported for each school. An applicant may travel from outside the city. Among four-year gymnasia the combined 4,569 places exceed 4,249 first preferences by 320. Within the public/state category alone, 3,400 first choices exceed 2,394 places by 1,006. This public excess was 1,006 in 2024 and 976 in 2025. All three are opening-round comparisons. The private-school figures for 2026 give 836 first preferences and 2,151 places. The church category has 13 and 24. One language programme's published entrant price demonstrates a possible cost constraint. It cannot explain the entire difference. The Patočka example shows how the admission threshold, capacity and competition for a place differ.

The Czech register limits pupils in a school and by field and form. Annual offers in the admissions data need a separate check against remaining headroom across cohorts. A recurring class can take four years to fill. Before choosing new construction, verify affordable places, sustained demand, subject teachers and achievable public transport with the schools. The recommendation has moved from a general presumption in favour of expansion to a case for testing a small number of locations. Evidence of excess first priorities is strongest for earlier selection. That does not establish a social benefit from additional early sorting. The policy paper argues for wider access to demanding work at the local basic school instead.

### Reconciliation and geography

The 2026 second-round capacity sheet holds 2,710 rows. Three repeat programme keys with blank AF as well as a numeric line. Every key has one populated capacity which agrees with both other versions. Results report 94 blank outcomes covering 515 places in the first round and 234 covering 1,424 in the second across all forms. Paired with the admissions snapshot, the earlier application count is also missing for all but one of these rows. Leave the outcomes unknown. In daytime non-shortened courses excluding NAS, the missing outcome capacity falls to 247 and 1,159 respectively. In all records with outcomes, accepted applicants and their five priorities reconcile. The residual adding four non-admission reasons and admissions then subtracting applications differs from zero in 91 and 21 records respectively. Avoid causal interpretations of reason counts or comparisons based on summing them. Three categories of founder are identified by the published label. More detailed source codes split the public category.

The arithmetic pool experiment keeps observed first choices fixed. Suppose every place inside one pool can substitute for every other place in that pool, including those offered to another family. Add the positive differences of first preferences less places after aggregating. For four-year gymnasia the excess drops from 4,648 at programme level to 1,451 if all of Czechia is one pool. Keeping the three founder categories separate even nationally gives 3,234. Neither exercise forecasts the result of rematching applicants. Real choices depend on eligibility, willingness to travel, costs, preferences and competition from other priority ranks. Equalising founders within a pool does not turn a private offer into a free one. Do not equate fees with a measure of family income.

### What we checked

The core extract, geographic totals and prices are reproducible with python3 tools/school.py after populating the cache. An independent XML reader compares the fields to each of the eight workbooks, and a separate SQLite calculation checks all location aggregates. The historical comparison repeats the grouping for 2024 and 2025 with the stated Cermat snapshots. The admissions and capacity dates are listed in EDCZAG. The income and workload inputs refer to different types of measurement. A national salary average in 2025 prices a scenario. It does not set the salary for a particular teaching position in 2027 or guarantee state finance. See the evidence guide for the formula.

The peer comparison uses the 2027 Dutch timetable, Education Inspectorate pp. 69–72 and the van Elk et al. abstract. SG evidence combines MOE level and posting tables, Table 23 of the statistical digest, and two accounts of early implementation at Deyi. These two articles are one school experience. The MOE content is extracted from its published HTML payload. PISA cannot measure the effect of this transition. The two Czech studies are older and share some of the data under discussion. Confirm more recent longitudinal evidence and any change to Czech funding law before recommending a national reorganisation.

### Fiscal tail and reader check

Opening an extra class each year for four years costs ten class-years during those years, then six more if the fourth cohort is the last. At the baseline constant payroll rate of 58,434 × 12 × 1.338 × 40 / 21, the respective totals are CZK 17,870,787 and CZK 10,722,472 rounded after aggregation. The two school-year examples are outside the preparatory work budget. In a real budget split each academic year between calendar years and show allocations, funded teaching hours, local expenses and the cost of finishing courses after closure to new entrants.

Rebuild the site to run the browser checks. The admissions search compares 8,191 daytime programme records across two rounds to every route and region summary, and exercises changes to sector, area, ORP, school name and round. The Czech statutory references use the linked consolidated texts. Confirm effective dates and the individual school's exact status before a filing. Future work should include the CLoSE longitudinal evidence, whether subsequent changes affect conclusions, school funding limits, final entry and travel by residence and transfer success.

### A reason to doubt the substitution argument

Greger, PIRLS 2001, Tables 1–2. Parental interest in applying varied considerably with education even in grade four. The response on prospects for further study ranks first both when families can name multiple reasons (64.3%) and when asked for the most important (33.4%). We use the table’s wording, which is broader than university. Intentions, realised applications and later outcomes are distinct. These older replies strengthen the case for evaluating take-up separately from learning. A parent may like local instruction and still seek a different admissions route.

The acquisition leads in longitudinal.txt include the CLoSE project description and a publication list. Neither is an impact estimate for a Czech pupil. The clearly labelled Slovak reform concerns the timing of an exam. The publisher page for the 2017 transition article was inaccessible in this pass. Direct examination of the Czech panel results is still owed.
