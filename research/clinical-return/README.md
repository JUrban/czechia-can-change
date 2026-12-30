# Who calls when the patient has a referral but no appointment?

Research note, Czechia, 30 December 2026. A change to the recommendation in the 0.25.0 working edition. Based on programme documents, a hospital's instructions, a pilot and public descriptions of the systems. We did not examine a clinical file, contact a patient, request an appointment or test any hospital's live systems. Keys refer to [the reading register](readings.csv) and [the handbook register](../../evidence/sources.csv). The examples for the service test are fictional.

Two comparisons change the design. [The Dutch intake](netherlands.md) explains who makes dates available and why a missed discussion differs from a missed examination. [Singapore’s switch to clinic distribution](singapore.md) follows the argument between a former organiser and a ministry responsible for results. To reproduce the bounds and illustrations run `python3 research/clinical-return/check.py` from the repository root. Add `--raw` for direct checks against the local acquisition cache.

**Payment and measurement update.** [The insurer's template](insurer.md) can reward coverage even when nobody can trace a positive result to a clinical conclusion. The claims field includes a code for partial examinations. The same note tests the public booking instructions in two hospitals in the same group.

## Start at the doctor who gave the test

Imagine a woman who accepts a stool test from her gynaecologist. She receives a positive result, discusses it and wants the recommended examination. Who at that surgery can tell her that a centre has accepted her referral? Who will see the conclusion, including a finding that arrives after the visit?

The old proposal asked each participating insurer to contract for a booking contact in each area. It left the existing coordinator's role obscure. Asking who owns the next call changes both the unit of intervention and what an insurer should pay for.

|Edition|What the direction actually says|Consequence for the test|
|---|---|---|
|Věstník 16/2024 p. 51, article 5 [HFC24]|GPs and gynaecologists can initiate testing. A registering GP coordinates. The specialist reports to the registering GP. The referral includes the test, evaluation date and numerical result.|The professional offering the test and the recipient of the report can differ. The six-month review sentence is absent from 5.2 in this edition.|
|Věstník 22/2025 p. 286, article 5 [HFC25]|The coordinator can now be a registering GP or a registering gynaecologist. The registering doctor assesses attendance and the conclusion within six months at the latest. The specialist still has to report to the registering GP.|Give the exercise to a gynaecologist and a GP serving the same fictional patient. Have each show the item in their own work list which would bring this back to their attention.|
|Věstník 14/2026 pp. 9–14, effective 1 January 2027 [HFC26]|The two coordinator roles and the six-month duty remain. Article 5.4 now specifies data collection and transfer to the shared health record. Article 3.1 still instructs the gastroenterologist to inform the registering GP of the result. Article 5.3 distinguishes reporting straight away from waiting for histology.|Ask for the final conclusion to be traced from the centre to the person responsible for reviewing it. A successful upload in itself cannot answer this question.|

The changes come from a comparison of the programme instruments linked together by the National Screening Centre [HFCLE]. These are directions to providers. Their existence tells us little about performance at an individual practice. The programme provisions alone do not tell us how an office handles two potential coordinators or how long a particular patient can safely wait. An earlier clinical need takes precedence. There is also a separate provision in article 3.1 on claiming specified follow-up around the upper age boundary. That is a reimbursement issue, distinct from clinical timing.

**Commission the missing task.** Before the next insurer amendment, take one practice agreement and its actual payment annex. Highlight what it buys under management code 15118. Article 5.6 links this to the test and its result codes. It does not by itself establish the value paid for a second call or which staff hours an insurer is already buying. The new management code 15108 concerns primary screening colonoscopy. It cannot simply be substituted for follow-up of a positive test. Ask to see the schedule covering existing staff time before authorising any supplement. Current local contracts have yet to be verified.

## Where a queue begins in Liberec

The public directory for the regional hospital lists a telephone number [HFCLB]. Match it to the hospital's own page. It is labelled **reception**. The hospital lists a different number for **ambulance, objednávání pacientů**, its outpatient booking contact [HFCLO]. Reception may transfer a caller perfectly well. No failed call is documented here. The same directory entry says 25 days after a positive test and 40 for a primary screening examination, with information dated 12 October 2026. A caller in December cannot treat either as a guaranteed offer. A quality test could start by asking both teams where they would direct a patient with a referral, which queue they would use and who would offer help if the right clinic was full.

The hospital offers calendar links for Tuesday and Thursday and says the declarations will be checked by telephone before the examination. It distinguishes prevention without symptoms and refers to a positive test on a GP's referral. The national programme also permits a gynaecologist to initiate the process. Would a woman with that referral know whether the calendar was for her? Let staff try a fictional case in a training environment, explain what they accept and change the instruction if necessary. There is no evidence here of the hospital turning her away. Calendar links do not establish how many slots are available or on which other days examinations take place.

Suppose the centre confirms a date but the patient lives alone. The department's adult consent form says that following analgosedation the person must leave with an escort and cannot drive until the next morning [HFCLDOC]. A patient learning this on arrival has a different problem from one who cannot reach reception. Ask about practical arrangements when offering the slot. Refer clinical choices back to the team. Document a safe alternative or a rescheduled date before treating a cancellation as unwillingness to continue.

There is some local evidence about fear. Kroupa and colleagues distributed questionnaires to students' relatives and University of the Third Age students in Brno in 2013–15. Of 375 with screening experience, 94 identified fear of the procedure or preparation as a possible problem for future participation [HFCVB, figure 2]. The sample and question cannot measure how many current positive results end in refusal. Offer discussion in private. A direction to keep calling somebody who has made an informed choice would defeat the purpose.

## Three different ways to lose contact

A Czech hospital may have its own calendar. The following three national services have distinct functions. The manuals describe capabilities. Their publication neither establishes use in Liberec nor proves that the systems communicate in a particular surgery.

1. **The electronic request.** NCEZ shows two quite different actions an institution can take after accepting a request. Marking it impossible to perform produces a notice. Returning it to circulation restores its new status and makes it available to other providers. In both diagrams the issuer is to be notified [HFCZAD, HFCZAP slides 12–13]. Take the second path. Who actually agrees to take the patient next? Availability to other providers cannot settle that.
2. **The appointment.** The Ministry offers the CRS to centres including those without a public booking system. Booking can be assisted [HFCRS]. Its setup guide starts with step zero, setting the insurers for the facility. Without that step patients cannot book even if a team prepared a calendar [HFCRC]. The admin manual also allows a centre to require confirmation. Approval and rejection both result in email to the patient [HFCRU]. Ask for a case in which the pending reservation is rejected, the address fails or a patient cannot read it. Can the office responsible for review find out in time? Check who could lawfully help by telephone. The manual cannot tell us whether anyone was stranded.
3. **The clinical conclusion.** NCEZ describes the right of a patient to limit sharing. The national statistics page lists colorectal screening participation and the colonoscopy result among distinct categories [HFCSZ, HFCEST]. That dashboard total spans several programmes. It cannot certify receipt, much less understanding. For a test with tissue taken, ask who brings the later pathology conclusion into the follow-up plan and explains it to the patient. Preserve existing restrictions on access. Agree how the authorised clinician will act if the data cannot be retrieved.

The three failures call for different remedies. A clinician reviews an impossible request. The booking team finds an alternative after rejection of a suitable request. The specialist and referring practice resolve a missing report. A person should not have to work out which computer was responsible.

## A Czech pilot falsifies two easy explanations

Go back to the National Screening Centre's 2022 report [CZMP, pp. 5–6, 19, 49, 53 and 58, figure 55]. The project and the wider insurance register could see different things. These cohorts predate the current programme rules.

**Arm A.** Of seven people with positive results, six agreed to the procedure. One attended a participating gastroenterologist. The national claims follow-up counted five people with a colonoscopy among those seven. At least four people with a claim lie outside that one recorded project attendance. A claims record also existed for a person with a negative result. Reasons for individual examinations are unknown.

**Arm C.** Start with 161 positive results. Of these, 134 agreed and 27 declined. Project gastroenterologists saw 79 of those who agreed. Separately, the analysis could link only 1,543 of all 1,860 project participants in this arm to the claims register. Figure 55 shows **143 linked positives**, with 102 having a screening or diagnostic colonoscopy recorded within the project's window. The report counts 182 days from the GP visit. Avoid silently replacing that starting date with the day the laboratory result became available.

|Reasoning from the margins|What follows|
|---|---|
|143 linked positives less 102 with a claim|41 linked positives have no matching claim in that window. There are also 18 positives outside the linked group.|
|Even if all 27 who initially declined were among the 41|At least 14 who initially agreed are among the 41. Earlier refusal alone cannot explain this group.|
|Even if all 79 project attenders were among the 102 with claims|At least 23 people with claims are outside the 79. The project list alone misses them. The overlap could be smaller.|

These are bounds on groups. They are **not** a count of lost patients or proof of a negligent provider. Consent can change. People may become ill, wait longer, be judged unsuitable or attend for another indication. The published figures do not pair consent, project attendance and claim for each person. A first operational review should therefore include people who accepted, declined or have no recorded answer and should check what happened next. Keep unknowns open.

## A change due on 1 January 2027

The historical national measure [CZFOLLOW] maps a positive stool test to 15121 and a colonoscopy to any of six codes including 15404. Beginning Friday 1 January 2027, article 5.7 of the new programme replaces that **non-screening** procedure code with 15405, 15407, 15415 and 15417. The positive-test screening codes 15101 and 15103 remain separately identified in article 5.3. A broad procedure match can include an examination for another reason.

Before releasing a new series the National Screening Centre and insurers should sign off a dated list of equivalent services and exclusions, including the treatment of 15403 and late claims. Test a December referral with a January procedure, a clinical exception, two claims for one examination and a patient turning 75. Publish both a broad claims match and a narrower follow-up measure where lawful and valid. Until checked, mark the break in the series. We have no evidence of an actual coding failure in the production extract.

## First decision for the Ministry

Use an existing centre review and a consenting referring practice to reconstruct one ordinary successful return, one uncompleted request and one late report. Work first with fictitious cases and staff from both sides. A controller would need to establish the lawful purpose, access and safeguards for any real review. Do not send person-level records to this project. The programme already examines centre waiting times. Under article 4 of the new text there is a procedure for findings, correction and reinspection [HFC26]. A centre average cannot include a request nobody received.

The new question for a regional director is whether the next hour should go to a scheduling assistant, a clinician or an extra examination. Put the strongest case for each in front of the insurer. Have the two practitioners who initiated the requests check the answer after a month. If the present route already works, retain it. If the obstacle is an actual shortage, a phone service alone leaves the patient waiting.
