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
