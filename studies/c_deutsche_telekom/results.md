# Deutsche Telekom: group revenue from T-Mobile US's earlier report (26 December 2026)

**Verdict: build with caution** (settled 26 December 2026, evening). By [the owner's decision](../recheck_passes/RULES.md), a verdict judges the early data: our formula against the best forecast made without T-Mobile's report. That forecast uses the company's own growth range and misses by 0.96%, against our 0.47%. Ours was closer in **10 of 14** quarters and 7 of the last 8. That just meets the bar for "worth building", but this test's own rules hold a verdict at caution when one more loss would break it. The text below was written before the decision. Its finding stands: our ratio step does not earn its place, so use the plainer sum.

**Question.** Deutsche Telekom of Germany owns most of T-Mobile US and counts all of its sales as its own. T-Mobile US reports first, in dollars. Does that report, turned into euros, give Deutsche Telekom's group revenue before Deutsche Telekom reports?

**Verdict on our exact formula: skip, by a hair** (changed from "build with caution" after the review). A plainer sum from the same report does as well as our formula: T-Mobile in euros, plus last year's rest of the group at its latest growth. It missed by **0.52%** against our **0.47%**. Ours was closer in **8 of 14** quarters. Caution needs a miss 10% smaller; ours is 9.9% smaller.

- **What the test first said.** The hardest rival it had named missed by 0.88%, and ours was closer in 10 of 14 and 7 of the last 8. That gave "build with caution".
- **Why it changed.** The rules fixed beforehand say that simpler uses of the same report count and must be beaten. This one was left out of the list. It stood in the tester's later checks but not on this page. The reviewer raised it after the scores.
- **A correction by the main session.** We first kept caution after the review. The Hong Kong bus test, finished the same day, failed by the very same rule because its rival had been named beforehand. A missing rival should not earn a better verdict, so this one is a skip too.
- **What remains true.** T-Mobile's report does show the group's revenue about 15 days early. The plainer sum beats the best forecast without that report (0.96%) in 10 of 14 quarters. Anyone who wants the number should use the plainer sum.
- **How firm is it?** Not very. Leaving out one quarter gives skip in 8 cases and caution in 6. About 20 older quarters on the company's own site could settle it, if permission comes.

**A pass proves an accounting link, not a discovery.** T-Mobile US is about two thirds of the group. Anyone can read its report, divide by the euro rate and add last year's figure for the rest. Analysts very likely do. We did not see their forecasts.

| Quarters | Our miss | Hardest rival | Ours closer |
|---|---|---|---|
| **Outside 2020 to 2023** | **0.47%** | **0.88%** | **10 of 14** |
| April to December 2019 | 0.71% | 0.61% | 2 of 3 |
| 2024 on | 0.40% | 0.95% | 8 of 11 |
| **Last 8** (October 2024 to September 2026) | **0.46%** | **1.19%** | **7 of 8** |
| 2020 to 2023 (not counted) | 1.11% | 2.47% | 11 of 15 |

Forecasts of a reported figure, not investment advice.

## The formula

Fixed and committed before any Deutsche Telekom report was opened. Nothing is fitted.

**Group = United States part + rest of the group**

- **United States part:** T-Mobile's dollars ÷ average dollars per euro in the quarter × the ratio seen last quarter. The ratio is the printed segment divided by T-Mobile's dollars in euros. It is close to 1; the two sets of accounting rules differ slightly.
- **Rest of the group** (Germany, Europe, business customers): the same quarter a year ago × its latest yearly growth.

## How much comes from T-Mobile's report?

| What the reader knows | Average miss |
|---|---|
| Year ago × latest growth, nothing else | 2.11% |
| The same, with the euro rate put in | 1.03% to 1.04% |
| **T-Mobile's report as well (ours)** | **0.47%** |

- **The euro rate alone brings about two thirds of the gain** over plain growth, and it is free to everyone.
- **T-Mobile's report brings about 0.6 points more.** Against the hardest rival that does not use it, ours was closer in 11 of 14 and 6 of the last 8.
- **The report gave the right side** of what the best reader without it would expect in 13 of 14 quarters.

## All rivals (14 counted quarters)

| Simple forecast | Miss | Ours closer |
|---|---|---|
| **T-Mobile in euros × last quarter's group-to-T-Mobile ratio** | **0.88%** | **10** |
| Year ago, each part at its own latest growth, euro rate put in | 1.03% | 11 |
| Year ago × latest growth, euro rate put in for the United States share | 1.04% | 11 |
| Year ago × T-Mobile's growth in euros | 1.33% | 12 |
| Company's growth range, with the euro rate | 1.63% | 13 |
| Year ago × latest growth | 2.11% | 12 |
| Company's growth range | 2.44% | 14 |
| Half and half, moved by the rate | 3.16% | 14 |
| Half year ago, half last quarter | 3.28% | 14 |
| Year ago × T-Mobile's growth in dollars | 3.35% | 12 |
| Last quarter moved by the rate | 3.40% | 12 |
| Last quarter | 3.68% | 12 |
| Year ago | 3.70% | 13 |
| Year ago moved by the rate | 4.53% | 14 |

The rivals that use T-Mobile's report count, because they read the same report on the same day.

**Company guidance.** It gives amounts for operating profit and cash flow, never for revenue. For revenue it prints growth ranges over several years: 1% to 2% a year until 2024, then about 4% a year from October 2024. **Corrected by the review:** the October 2024 paper also prints a range for revenue outside the United States, 2.5% to 3% a year. It was read but not named as a rival (see "Why only caution"). The yearly outlooks we found use only words, such as "slight increase".

**Added by the review: the rival that was left out.** T-Mobile's sales in euros, with no ratio, plus last year's rest at its latest growth. It is our formula without one small step.

| Left-out simple forecast | Miss | Ours closer | Last 8 |
|---|---|---|---|
| T-Mobile in euros + rest at its latest growth | 0.52% | 8 of 14 | 4 of 8 |
| T-Mobile in euros + last year's rest, plain addition | 0.89% | 11 of 14 | 5 of 8 |

Our miss is 9.9% smaller than the first one's; "caution" needs 10%. So the ratio step adds almost nothing. The first line was already in `out_checks.txt`, but these results did not mention it. See `review.md`.

**Side versions** (never decide): rest of the group flat 0.89%; ratio of a year ago 0.47%; ratio of the last annual report 0.41%. So one main form and three side forms were tried.

## The United States segment on its own (does not decide)

| | Our miss | Hardest rival | Ours closer |
|---|---|---|---|
| All rivals | 0.13% | 0.27% (T-Mobile in euros, no ratio) | 11 of 14 |
| Rivals without T-Mobile's report | 0.13% | 1.48% | 14 of 14 |

This is near-perfect because it is almost the same number twice. T-Mobile prints no range for total revenue in the papers we opened, only for revenue from services; its own site was not used.

## Why not better

- **The rest of the group makes nearly all the miss:** 0.47% of group revenue, against 0.08% from the United States part. We have no signal for it.
- **Growing the rest matters, but not always.** Leaving it flat misses by 0.89%, yet that version was closer in 5 of 14 quarters and in 4 of the last 8. If it counted as a rival, ours would win 9 of 14, which is caution too.
- **Using the company's own growth range for the rest** misses by 0.61% and splits the wins 7 to 7. (Corrected by the review: the range for business outside the United States was in print for only 9 of the 14 quarters; there it misses by 0.56%, ours by 0.47%, and ours was closer in 4 of 9. For the other 5 the test used the whole group's 1% to 2%.) This was tried after the score, so it proves nothing, but it shows how thin the margin over a careful reader is.
- **Leaving out one quarter:** still "worth building" in 4 cases, caution in 10, never skip.
- **Four wins were by less than 0.25 points.** With 0.25% of random error added, the result is caution or better in 98% of tries; with 0.5%, in 82%.
- **Only 14 quarters, and only three before 2020.**

## Odd quarters

- **October to December 2025 was our worst counted one (1.3% too low).** The rest of the group grew about 3% after shrinking slightly the quarter before.
- **April to September 2020 (not counted):** we were 3.5% too low, then 4.9% too high. T-Mobile had just bought Sprint. The ratio jumped from 1.01 to 1.08 for one quarter and back, and our rule carries a jump forward. The next large purchase could do the same.
- **July 2021 to June 2022 (not counted):** four quarters were later reprinted about 1% lower after a change in how resold software is booked. We used first prints.
- **None of the 14 counted quarters rests on a restated figure.** For the 11 since 2024, the year-ago figure printed beside the result equals its own first print. For the three in 2019, see the 2018 check under Sources.

## Lead: middle 15 days, shortest 8, longest 26

- **T-Mobile's side:** the day its quarterly or yearly report was filed, from the regulator's data file (`signal.csv`). Its press release may come earlier; we did not check.
- **Deutsche Telekom's side:** the date of its results (`documents.csv`).
- **No counted quarter was lost** to the five-day rule. One in 2020 was (3 days).
- **Does Deutsche Telekom say it earlier?** Quartr lists no paper between the two dates in any counted quarter.

## Next forecast: October to December 2026, results due 25 February 2027

T-Mobile's figure is not out yet; last time it was filed on 11 February. Until then the formula has one gap:

**Group (million euros) = T-Mobile's dollars (million) ÷ 1.104 × 0.999 + 11,264**

- **Stand-in today: about 34.9 billion euros.** It assumes T-Mobile grows 7.4% again, to 26.1 billion dollars. That is probably a little high: the purchase of UScellular in the summer of 2025 still lifted the July to September growth, but was already fully in the last quarter of 2025 (its date is from memory; the review found the purchase, and that of Metronet, confirmed as completed in 2025 in the company's report for January to September 2026).
- **Each 0.1 billion dollars more or less** moves it by 0.09 billion euros.
- The euro rate is the average to 23 December and must be updated.

## Quarters we could not use

- **2014 to 2018 is missing.** We aimed for it. Quartr has Deutsche Telekom's quarterly papers only from January to March 2019 on. January to March 2019 itself could not be forecast, because the growth of the rest needs older quarters.
- **The company's own site was left alone.** Its robots file allows reading, and its disclaimer sets no limits. But its "terms of use for media content" cover "publications" and "website text", allow them only for journalism, and say: "Any use beyond these Terms of Use requires the prior written consent". Whether that covers the investor spreadsheets is unclear.
- **To add about 20 quarters:** the owner could rule on this, or ask Deutsche Telekom's investor relations.
- **The analysts' average forecast** sits on the same site, so it was not opened or scored.
- **The company's report site** (report.telekom.com) could not be opened safely: its security certificate failed the check.

## Sources and terms

- **Deutsche Telekom:** 31 quarters read on Quartr under the owner's standing permission. Its figures stay in the local data folder; page and document numbers are in `documents.csv`, fingerprints in `local_files.sha256`.
- **October to December 2025:** the release on Quartr has empty tables. The group figure is from the results slides. The United States figure is the year (as printed in May 2026) less nine months.
- **The four 2018 quarters** come from the 2019 papers. They add up to the 2018 total printed in February 2019, so nothing had been restated.
- **T-Mobile US:** data.sec.gov, first-filed values, two revenue labels joined. Where both exist they agree exactly.
- **Euro rate:** European Central Bank daily rates, from the file saved by an earlier study.

## Order and slips

- Rules and scorer 084bab4, inputs 584243c, first score bec24c3 (`out_first.txt`, unchanged). No amendment was needed.
- **Slip 1:** the call for the first report went out in the same message as the commit of the rules. It was queued behind it, but Quartr keeps no log we can show.
- **Slip 2:** requests to telekom.com were 7 seconds or more apart; the brief asks for 10 on new hosts.
- **Before the rules were fixed,** the scorer was tried on made-up group figures with T-Mobile's real dollars. That showed how predictable T-Mobile's own growth is. No rule changed afterwards.
- **Seen beforehand:** the United States share for January to September 2026 (65.7%). Without 2026: 0.47% against 0.95%, 8 of 11.
- **From memory:** the day of the company's 2018 investor event, where the first growth range was set (24 May 2018, unverified). The range itself was read in 2021 slides. It only matters for the three quarters of 2019.
- **Reviewed** by a second reader on 26 December 2026: see `review.md`.
