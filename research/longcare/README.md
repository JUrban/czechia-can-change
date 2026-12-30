# Who takes responsibility when the hospital cannot find care at home?

First examination of registers 08 and 09, 30 December 2026. Working material for review. The [source inventory](reviewed.csv) contains URLs, observation dates and file hashes. These findings do not establish the frequency of unsafe discharges. No information on individual patients was requested.

## A correction that can be made now

The Ministry of Health article *Propuštění z nemocnice* on NZIP (LTNZ290, updated 5 October 2020) directs the provider to notify Prague City Hall where a patient with permanent residence in Prague is to leave without follow-on care arranged. The law changed.

1. Act 290/2025 article I point 123 expressly amends §47(2) of Act 372/2011. The words *Magistrát hlavního města Prahy* were replaced by *místně příslušný úřad městské části hlavního města Prahy*. Article XVI sets commencement at 1 January 2026 (LTA25290). Compare the consolidated paragraph in LTHOSP. The specific Prague direction uses the patient's permanent residence. Elsewhere the paragraph names the office of the municipality exercising extended powers, also by permanent residence.
2. The same paragraph separately requires timely advance notice to the person providing care where the patient cannot manage unaided. A message to an authority is insufficient evidence of an actual care arrangement. The qualification concerning minors with serious family difficulties needs its own procedure.
3. Prague 7's *Oddělení sociální práce* explicitly describes working with healthcare facilities on urgent discharge or transfer and subsequent care (LTP7S, sentence beginning *Ve spolupráci se zdravotnickými zařízeními*). This establishes an existing function in one district. It establishes neither a secure submission channel nor 24-hour staffing. Under Act 131/2000 §32 the statute of Prague matters for delegated powers (LTPR10). Verify which district exercises which function for each address before issuing a citywide directory. Access to the central city's statutory material was blocked by a human-verification page. Do not extrapolate a route from a general contact listing.
4. Under Act 108/2006 §92(c), the office receiving notice investigates whether social care is needed and facilitates provision. If it cannot be provided, the office must inform the healthcare provider without delay. Section 92(a) separately concerns necessary immediate help to prevent danger to life or health. Section 52 describes residential social services in inpatient facilities for certain people who no longer need inpatient treatment but cannot yet leave without assistance (LTSOC). Check registration, funding, patient choice and the duty appropriate to the case. This provision alone cannot establish that a local place is available.

**Proposed first step.** The Ministry and NZIP editorial team should correct the Prague sentence, update the date and add a maintained address lookup once validated. A hospital social worker and a district lead can walk through three fictional cases with no personal data. Include a Prague patient staying with family elsewhere, a Friday transfer with no confirmed carer and a referral the office cannot fulfil. Verify identity of the receiver, lawful channel, immediate escalation, the answer to the ward and who obtains the first visit. A letter marked sent cannot close the case. Verify current routing in hospital systems before stating that anyone used the old webpage or that a referral was misdirected.

## What Czech service use can tell us

[ČSÚ tables](czech.csv), LTMZI, tables one to four, 2018–25. The first three count facilities, beds and residents on 31 December. The fourth counts users during the year. LTMZM distinguishes residential, outpatient and field delivery.

|Series|2018|2025|Change|
|---|---:|---:|---:|
|Older people's homes, beds|37,048|34,982|−5.6%|
|Special-regime homes, beds|20,075|27,916|+39.1%|
|Pečovatelská služba, clients|103,312|89,341|−13.5%|
|Respite, clients|12,807|16,974|+32.5%|
|Personal assistance, clients|9,716|12,491|+28.6%|

The first line alone would give a misleading account of residential supply. The two kinds of home serve different needs. Before buying beds, separate new construction from conversion, places staffed at night, refusals and cases in which an accessible place was too far away. Count a person once per defined period and service where possible. Do not add across services. In an older ČSÚ article (LTMZP, January 2019), a lunch delivery and help with hygiene illustrated how different the intensity of a single reported client can be. Seek purchased and delivered hours by task and timing, including short visits, travel and weekends.

[Home healthcare](home-health.csv) is a separate clinical reporting system. The A089 workbook (LTNZ1811, LTDB1, export 12 June 2026) reports 197,787 patients and 9,557,762 visits in 2025, including 158,642 patients aged 65 or over. In 2018 it reported 139,824 patients and 6,445,616 visits. Coverage, provider mix, classification, intensity and age composition could all change. Rising clinical contacts cannot demonstrate that a family was helped with meals, washing or a full night of care.

**Data checks.** Sheets 2 and 4, rows 9–10 and 12–17, national years 2007–25 and 14 regions in 2025. All 2025 regional counts add to the national fields. LTDB2 p. 4 locates the regional denominator by provider. Interpret regional differences cautiously where people cross boundaries. National labels retain the 2021 and 2024 exclusion flags, see rows 22 and 23. Procedures were blank through 2013. The 2014 half units are as supplied. Binary noise below one millionth has been removed. On p. 2 the method says non-reporting units are excluded, while row 21 describes approximation of missing entries. Establish whether these refer to different types of non-response before inferring a trend in access.

**Money and services.** LTPNP lists monthly care benefits for adults from 1 January 2026 of CZK 1,300, 5,400 and 14,800 for grades I through III. For grade IV it distinguishes CZK 23,000 for the listed residential arrangements from 27,000 in other cases. Verify the setting, special procedure and effective year. Print 125 became Act 92/2026 (LTPH125). The CZK 2,900 to 3,000 change from January 2027 in articles II(1) and III of that Act concerns mobility support under another law (LTPAR). Keep the care-benefit calculation separate. Audit 24/10 (LTNK24 pp. 2–3) covers CZK 5.97 billion for 664 infrastructure projects, with 14 examined. The auditors generally found useful investments and questioned vehicle quantities under one call. Establish what an additional vehicle, driver and staffed route would deliver together before assuming capital support buys visits.

## Why some waiting lists exaggerate the gap and others hide it

The Dutch Long-term Care Act applies to a particular population with a high need for care. CIZ assesses eligibility. Home arrangements must be feasible and cost-efficient, with safety considered by the regional office (LTNL). The [national waiting file](dutch.csv) groups 81,360 published spreadsheet rows by date, sector, status and recorded Wlz care, weighting by N_clienten. Each date is a snapshot. The six totals from June to November 2026 range from 19,772 to 21,327. They cannot be combined into an annual number of people.

On **1 November 2026** the reported total was 21,286 across three sectors. In nursing and care (VenV) the breakdown was as follows.

|Status|With Wlz care|Without Wlz care|Total|
|---|---:|---:|---:|
|Urgent placement|286|129|415|
|Active placement|4,440|418|4,858|
|Waiting for a preferred arrangement|13,414|319|13,733|
|Total|18,140|866|19,006|

The published waiting figure excludes precautionary registration. The preference group makes up 72.3% of this sector's list. About 95.4% of people waiting have a recorded form of Wlz care. Existing support may still be inadequate. Someone without recorded Wlz care may have help through family or a different scheme. Neither 19,006 nor 866 measures the number stranded after discharge. See LTNLWAIT, update 16 December, LTNL1 and calculation rules LTNL2 (version 12, November 2023) §§1.5–1.7, especially pp. 10–11 on precedence and concurrent forms of care.

**Transfer.** Start in Czechia with urgency, acceptable alternatives, support already in place, the hours left uncovered and time to the next offer. Keep the date of the original request when a preference changes. A refusal of an unsuitable placement must not end support. Verify which data the hospital and social services may use at each step. The Czech coordinator has no Dutch entitlement system behind them.

## What could actually bridge the gap

Singapore's Ministry of Health reported a daily average of 220 medically stable patients who had stayed more than 21 days in public hospitals over the prior three years. It specifically lacked a count attributable to unavailable arrangements at home (LTSG7, 9 January 2023, answer 4051). The threshold refers to stay length. There is no basis to count 21 days of preventable delay per person. The reply described a time-limited Interim Caregiver Service. The later HPC+ answer (LTSG4, 8 September 2026, 2719) gives Czech assessors a better question than whether a relative exists. Can the person actually sustain the programme and when is relief needed?

The [capacity table](singapore.csv) compares 2023–25 Ministry figures (LTSG11 tables 2–3, notes 5–10, and LTSGX rows 25–28, 45, 47). Nursing beds rose from 19,201 to 21,056, including chronic sick services. Public classification does not establish a public operator. Home care places rose from 11,900 to 15,400 in the revised series. The HTML separates a footnote 9 from 9,100 day places in 2024. The spreadsheet text joins them. No annual user count follows from a place count.

On 4 November 2025 the Minister gave a median nursing-home wait of about a month and a 2030 plan of 31,000 beds (LTSG8, 556). Neither supplies the upper tail or a causal estimate. Another tempting number, about 75% returning to an enrolled clinic in 2025 and 2026, refers to NHG Health specialist outpatients (LTSG9, 3 November 2026, 2304). The answer cannot support an all-cluster inpatient discharge rate.

## Second investigation

Find actual local prices and the hours providers can guarantee. Trace who pays for short-term help, home nursing and respite during a benefit assessment. Check fee caps, refusal procedures, the rights of unpaid carers and working-age disabled people, and the respective responsibilities of hospitals, insurance funds, district offices, regions and the state. Compare an improved handover alone, reserved help and residential capacity. Seek trial evidence on avoidable readmission, caregiver burden and harm. Price travel, standby and failed referrals. Include weekends, people who live alone and a district with long journeys. Verify the city directory and current statute before recommending any operational routing.

To rebuild from the repository root, collect only the records in reviewed.csv. Preserve that file before refreshing. If a body changed, compare the editions before re-running the extraction. The script accepts an optional output directory.

```sh
python3 -c 'import csv; [print(r["key"],r["url"]) for r in csv.DictReader(open("research/longcare/reviewed.csv"))]' > /tmp/lt-inputs.txt
python3 tools/collect.py /tmp/lt-inputs.txt
python3 tools/longcare_first.py tmp/lt-review
diff -u research/longcare/reviewed.csv tmp/lt-review/reviewed.csv
```
