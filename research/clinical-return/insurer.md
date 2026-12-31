# What the insurer can pay for without knowing the outcome

Research note, Czechia, 30 December 2026. A close reading of [the sources](readings.csv) for the [return from screening](README.md). The model is VZP PLUS for 2026. These are public templates and hypothetical calculations. Actual signed terms, other payments, settlement practice and behaviour are unverified.

## Give the insurer two practices with the same patients

An established provider has 1,000 women aged 45–74 registered with VZP across its gynaecology offices. Assume it fulfils all entry conditions, signed both required addenda on time and has accepted registrations and eligible services. Hold everything else fixed. Apply **only article V.3**, the colorectal prevention component of VZP's 2026 model addendum. The webpage's short prevention table mentions breast and cervical screening. Open the linked model and read the third item on page 5 [HFCGYB, HFCGYP].

Take an invented pair of practice histories. In each, exactly 600 women qualify under the coverage definition, including twenty with a new positive stool test. In the first history every one of the twenty receives appropriate follow-up and a final explanation. In the second no one can yet tell the practice what happened to any of them. With no change in coverage, the model component is the same in both cases. Both qualify for 40 crowns per registered eligible woman, or 40,000 crowns. The test itself counted. It counted with either result.

This is a defensible way to reward screening reach. It leaves another objective open. The service can increase coverage and still lack the time or information needed to follow a positive result through to its conclusion. A doctor who helps one of the twenty get an examination changes the care received. That examination cannot put her into the same numerator twice.

### How to reproduce it

* The denominator is eligible VZP registrations in specialty 603 at 31 December 2026. Use people across the provider's sites. Resolve duplicates according to the insurer's rules. The example uses a fixed denominator for clarity.
* Count a woman with either stool test result code 15120 or 15121 in 2025–26, **or** with one of 15101, 15103, 15105, 15107, 15403 or 15404 in 2017–26. The long window concerns the procedure. It need not follow a recent positive result. For the improvement comparison the reference list is at the end of 2025 and the two windows move back a year.
* For a provider outside the new-contract exception, coverage of at least 60% earns CZK 40 per eligible registration. If this condition fails but coverage rose by at least five percentage points, clause (b) says CZK 5 for each percentage point of improvement. The model separately provides a 30% threshold without that improvement route for a provider whose underlying contract took effect on or after 1 January 2026.
* Article I.4 gives reporting by 5 April and recognition by 30 April 2027 for evaluated 2026 services. Article VII specifies registration reporting by 5 April, recognition by the capitation centre, a foreign-insured exclusion and financial settlement by 30 June 2027. Article VIII covers timely acceptance by 30 November 2026. A new demand in December cannot rewrite an accepted agreement unilaterally.

## A boundary case for VZP to settle in writing

Use whole percentage points so the result does not depend on rounding. Amounts below are crowns for the 1,000 eligible women in each example. The last column changes the prior year only.

|Current coverage|Starting at 49%|Starting at 55%|
|---:|---:|---:|
|53%|0|0|
|54%|25,000|0|
|57%|40,000|0|
|58%|45,000|0|
|59%|50,000|0|
|60%|40,000|40,000|
|61%|40,000|40,000|

For the first history at 59%, a ten-point improvement gives 10 × 5 × 1,000. At 60% the condition for clause (a) is met, so the opening words of clause (b) no longer apply. That gives 40 × 1,000. **The additional ten qualifying women would lower this component by 10,000 crowns on that reading.** In the second history the same ten would increase it by 40,000. We found no express cap on the improvement calculation in article V.3. We have no evidence of an actual lower payment, deliberate avoidance of screening or even a provider with these exact figures.

The billing team may already apply a ceiling, a different interpretation of the point count or an amendment to the specimen. Give it the two examples without proposed answers. Ask for the operative signed wording with identifiers removed, the settlement calculation and a procedure for correcting a disputed result. If the example cannot occur, publish the provision that excludes it and withdraw the warning about payment. Retain the test when the next contract is drafted.

For a **future** contract a ceiling of CZK 40 on the improvement component removes this particular fall. It also removes some upside for fast improvers below 60%. Another option would protect the highest earned amount when the threshold is crossed, with a higher potential cost. Before choosing, have VZP replay both versions on prior accepted provider totals. Show the distribution across starting points and list sizes, the change in total payments, and whether a practice adding hard-to-reach patients could lose. Keep these questions separate from buying additional help after a positive result.

## The doctor next door faces a different rule

The GP programme's published payment conditions include a **reduction** of 10% of the specified bonus base per listed failing, with an exception for a preferred-area item. Its last test refers to a threshold of 20%, ages 50–79, and a 2025–26 window for the listed tests and procedures. The online numerator text refers to registration on 31 December 2025 and the denominator to 31 December 2026. Those dates need checking against the actual addendum before reusing them. A growing practice could be sensitive to which list counts. VZP's Telč worked example bundles participation in national programmes and illustrates a different calculation [HFCGPU, HFCGPC, HFCGPB].

It would be wrong to compare that 20% mechanically with 60% for gynaecology or infer a common reward per referral. Neither formula is the programme eligibility rule. A woman aged 47 can be eligible for screening without being counted in this particular GP test. Which practice received the result and which practice took responsibility for review are separate questions again.

## What a K in the national file actually proves

The earlier Czech pilot included code **15403** among its diagnostic procedures [CZMP, pp. 12, 14]. The published NZIP indicator combines the same code with five others into K [CZFOLLOW]. Check the individual description against the payer's dated VYKONY schedules [HFCVSC]. In January 2020 and 2021 [HFC41A, HFC80A], January and November 2024 and June 2025 [HFC16, HFC31, HFC49], December 2026 and January 2027 [HFC83, HFC84] it describes an **incomplete colonoscopy or sigmoidoscopy**. The December 2026 description even allows an intentionally incomplete examination in a known clinical situation. Different circumstances can justify different care.

An analyst with only the broad K field cannot separate those from complete examinations. The 35,702 linked records for 2024 cannot be labelled 35,702 completed diagnostic workups. The number of incomplete procedures within them is unknown. Conversely, an unlinked record need not be a missed procedure. The two errors can run in opposite directions. The pilot bounds refer to claims and remain valid on that reading.

VZP's December and January schedules corroborate the retirement of 15404 and appearance of four replacement codes [HFC26]. They also show 15118 at 278 then 285 points. **Points are not payments in crowns.** Multiplying by patient counts alone cannot tell an insurer whether a practice can hire a nurse.

Ask for an authorised aggregate distinguishing only an incomplete examination, a later complete one, a different clinically agreed end point, and no known conclusion. Have clinicians agree definitions, order multiple events and review a small sample before making a payment depend on this distinction. Preserve clinically justified exceptions and refusal. Never reward a repeat procedure solely to turn a code into a favourable outcome.

## Try two entrances in the same hospital group

At Karlovy Vary the national directory's telephone contact agrees with the booking contact listed by the gastroenterology and endoscopy service. The hospital gives hours for booking. At Cheb the directory number and the hospital's booking number differ. The hospital also mentions a move and describes preventive screening for patients over 50. That wording omits part of the current age range, which begins at 45, and a reader could confuse an initial preventive examination with the referral after a positive result [HFCKV, HFCKVP, HFCCH, HFCCHP, HFC25].

We did not call either number. Both may work. The group has a useful internal comparison before it buys any software. Ask each team to route an agreed test enquiry from a 47-year-old with a positive result and a gynaecologist's referral. Do this as an internal rehearsal without taking a real slot or making a false patient record. Check who can answer, how a call transfers and what happens outside booking hours. The directory's waiting estimates are dated June for Cheb and August for Karlovy Vary. They cannot establish who gets an appointment sooner today. Publish a date and a named service responsible for checking both listings when a unit moves.
