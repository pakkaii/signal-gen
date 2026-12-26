# Independent review: veterans' home loans and homes closed

## Verdict

**I agree: skip.** I read the loan files again and rebuilt the score with my own code. Every main number is the same.

| | Tester | Review |
|---|---|---|
| Builder-quarters counted, dates | 57, 16 | 57, 16 |
| Our formula's average miss | 5.05% | 5.05% |
| Hardest rival (same formula, national new-home count) | 4.35% | 4.35% |
| Ours closer | 24 of 57 | 24 of 57 |
| Ours closer, last eight dates | 17 of 42 | 17 of 42 |
| Starting point, no loans | 4.75% | 4.75% |
| Each date counted once: ours, rival, dates won | 4.64%, 3.97%, 5 of 16 | same |

The bar for caution is a miss at least 10% smaller, with half won. Ours is 16% larger.

**How sure is it?** That the loans did not help is safe. That they made the forecast worse is less sure: with one number per date, the gap to the starting point is 0.4 points, about 1.5 times its usual error.

## Are the loan counts right?

**Yes.** All 361 counts in the 63 files match.

- Only visible sheets named "Purchase" were read. The hidden sheets in later files are not used.
- Lenders with two names are added together. The formula's months are single months, not running totals.
- The department's own file for the year to September 2017 equals the four quarter files for D.R. Horton, Pulte and M/I.

**One gap, not disclosed.** For NVR that year file shows 24 more loans. The five oldest files list only the 300 largest lenders, so NVR's smaller second name is missing. Adding 24 loans to each gives a miss of 5.02%. No effect on the verdict.

## Are the homes and forecasts right?

- **D.R. Horton:** all 33 closings, and every backlog used, are in the saved releases.
- **M/I, January to March 2025** (the largest miss) and **Century, October to December 2025:** both match the releases on Quartr. Century's four quarters add up to its printed 10,387.
- **Pulte, January to March 2026:** forecast, closings and backlog match the call.
- **Century, January to March 2025:** the call does say "similar to Q1 2024 levels". Taking that as 2,358 is fair.
- The other typed figures for these builders were not checked against their sources.

**One error.** In mid-September 2017 D.R. Horton cut its forecast for July to September to about 85% of backlog. The call of 9 November 2017 says so. The test used July's 88% to 90%, so the newest version was not used. With 85%, ours is 5.03% against 4.39%, closer in 25 of 57. Still a skip. I did not search for other changes between results days.

## Was the order right?

- The rules, scorer and loan counts were committed at 16:12:16, the inputs at 16:17:16 and the score at 16:17:17. The rules, scorer and first output have one commit each. Running the scorer again gives the same text.
- **Two weak spots.** The inputs and the score are one second apart, so git does not prove the inputs came first. The inputs name 72 Quartr documents, and Quartr calls are not logged. Five minutes is a tight fit for reading them one at a time, so the record cannot show that none was opened before the rules were fixed.
- I found no sign of a choice made after the results. The result goes against the idea, so there was nothing to gain.

## Were the 31 builder-quarters rightly left out?

**Yes, under the rule fixed beforehand.**

- The files for October 2023 to November 2024 were posted on 13 February 2025, and the date saved inside each is the same day. They were saved again then. Earlier copies may have existed, but these files cannot show it or what they said. The internal creation date is only that of a template from May 2023.
- January to March 2018 was made on 25 April 2018, so it was truly late.
- The file for April to June 2018 was made on 11 July but saved again on 10 October. It may have been in time.
- I know of no permitted proof of earlier posting. The Internet Archive is barred to us.

**It would not change the verdict.** If every file had been on time, with all three months each quarter: 88 builder-quarters, ours 5.30%, hardest rival 4.98%, closer in 41. For 2024 alone: 6.45% against 6.17%, closer in 12 of 24.

## Were the rivals fair?

- **In print:** the national figure was out at least five days before results every time.
- **First prints or revised?** First prints, for both this year and last year. All sums match the saved releases. Using last year's month as reprinted in the new release gives 4.39% instead of 4.35%.
- **Extra help?** It uses last year's quarter as its base, while the loans use the last four quarters. That is a real difference in design. I gave the loans the same base: 4.38%, against 4.39% for the rival at the same weight.
- **What the rival owes to the count: almost nothing.** The same formula with plain "year ago" and no count misses by 4.39%. So the test does not show that the national count is useful. It shows that neither count adds to last year's quarter.

## Could one change turn the verdict?

**No.** All of these were chosen after the score, so they could not have earned a pass anyway.

| Change | Ours | Hardest rival | Closer |
|---|---|---|---|
| Fixed weight 5% on the loans | 4.51% | 4.58% | 32 of 57 |
| Fixed weight 10% | 4.49% | 4.42% | 29 |
| Loans alone | 18.27% | 4.75% | 12 |
| No shift of the loan month | 4.99% | 4.33% | 23 |
| Shift doubled to 40% | 5.19% | 4.39% | 23 |
| Base: same quarter a year ago | 4.38% | 4.39% | 27 |
| Larger allowance for drift (10%) | 4.42% | 4.35% | 30 |
| More trust in the starting point | 4.52% | 4.41% | 30 |
| Builders without a forecast only | 6.53% | 5.49% | 8 of 23 |
| D.R. Horton only | 3.71% | 2.41% | 5 of 15 |
| Without D.R. Horton | 5.53% | 4.65% | 16 of 42 |

Leaving out any one builder or any one date also leaves a skip. So does the best of a small table of two changes at once: 4.36% against 4.41%.

## The strongest objection

The formula leaned too hard on the loans, above all for NVR (a weight of about 42%). With a lighter touch the loans beat the bare starting point by about 5% to 7%. But that is found afterwards, is short of the 10% needed, and only equals what last year's quarter gives for free.

## Access and privacy

- **Requests:** 71, all answered normally. The shortest gap on one site was 11 seconds. The robots file bars four folders, none of them used. The copyright page allows use of the figures.
- **D.R. Horton:** the releases came from www.sec.gov in November 2026, saved by an older study. The site is now barred to scripts. The reuse is disclosed as slip 2 and nothing new was fetched. Without D.R. Horton the verdict is the same.
- **Quartr:** two moments of calls sent together are disclosed. Quartr refused nothing.
- **Private details:** none in committed files. Loan files and terms pages stay in data/, which git ignores. The committed tables hold counts and company figures, not documents.

## What I corrected in results.md

Each is marked "Corrected by the review":

1. NVR's missing second name in the oldest files.
2. D.R. Horton's newer forecast of September 2017.
3. The hardest rival's lead does not come from the national count.
4. Two side versions and "loans alone" used some files posted too late, which flattered them.
5. What git does and does not prove about the order.

## Files and a slip

review.py is my code; out_review.txt is its output. I had read score.py before writing it, but it shares no code with it. For the reprinted national figures it uses the older NVR study's table reader. Five Quartr documents were opened and no other site. **My slip:** the last two Quartr calls went out together, not one at a time. Neither was refused.
