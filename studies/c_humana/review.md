# Independent review of the Humana test (25 December 2026)

**Verdict I would record: build with caution.** The sums are right, but the pass hangs on one quarter won by half a million dollars. My code is `review.py`, its output `out_review.txt`.

## What decides the verdict

1. **One flipped quarter.** 13 of 18 is 72%; 12 of 18 is 67%, under the 70% bar. April to June 2018 was won by 0.5 million dollars out of 13,713. Humana prints whole millions, and true premiums 0.3 million lower would have lost it. `DEEP_TEST_PROTOCOL.md` (rules after the Steam review counts test): "If one flipped period fails a bar ... say so and hold at caution."
2. **January to March 2018 should probably count.** The frozen rule counts quarters outside 2020 to 2023 "with all five simple forecasts and the main form available". Its list of quarters was only "expected". The guidance (55.8 to 56.4 billion) was given in February 2018, before the forecast date, so all five exist. Adding this quarter, a loss, gives 13 of 19 (68%): caution.

The caution bar is met either way: the miss is about 30% smaller and over half are won.

## The rebuilt score

My forecasts match the study's within 0.1 million dollars.

| Our wins, our miss v rival's | All guided (31) | Counted (18) | Last 8 | January to March (4) | Rest (14) |
|---|---|---|---|---|---|
| Year ago x latest growth (hardest) | 16, 2.08 v 2.31 | **13, 1.50 v 2.13** | 6, 1.75 v 2.33 | 4, 4.16 v 6.17 | 9, 0.74 v 0.98 |
| Last quarter | 13, 2.08 v 3.92 | 9, 1.50 v 3.31 | 5, 1.75 v 4.04 | 4, 4.16 v 12.67 | 5, 0.74 v 0.64 |
| Company guidance | 19, 2.08 v 3.29 | 14, 1.50 v 3.82 | 6, 1.75 v 4.31 | 1, 4.16 v 2.24 | 13, 0.74 v 4.27 |

The other rivals are far weaker (6.26% and 11.15% on the counted quarters). So is the two-year average the protocol asks for (14.35%), which the study left out.

| Which quarters count | Won | Miss |
|---|---|---|
| As counted | 13 of 18 (72%) | 1.50 v 2.13 |
| Plus January to March 2018 | 13 of 19 (68%) | 1.50 v 2.07 |
| All from 2017 | 15 of 23 (65%) | 1.58 v 2.19 |
| Without April to December 2024 | 13 of 15 (87%) | 1.55 v 2.43 |
| Only quarters with a proven file date | 7 of 11 (64%) | 1.86 v 2.41 |

The fourth row drops three known losses after the score; the frozen rule keeps them.

## Do the member files add anything?

**Not beyond "last quarter" plus guidance.** That mix misses by 0.99% and beats us in 12 of 18, and in 5 of the last 8. From April to December our forecast called the direction of change right in only 5 of 14 quarters and was too high in 11.

No rule I found requires this combined rival. It is information only, but it is the best reason not to build.

## Order of work

- Rules and scorer were committed at 14:45, inputs at 15:34:20. The score was saved at 15:34:29. `out_first.txt` never changed; re-running the scorer reproduces it.
- `frozen_amendment.json` was saved at 14:54:50. The member files for January to March 2018 arrived at 15:19, so our forecast for that quarter could not have been known. The choice looks honest, but I think it misread the rule.
- The file holding every reported total (`data/sec/facts.json`) was on disk two and a half minutes before the rules were saved. The study says no amounts were read; that cannot be checked.
- `members.py` was edited after the freeze to skip a duplicate file. No effect, but the amendment omits it.

## Figures and timing

- All 52 quarters of premiums and revenue match the first filing in the SEC data. I found no revised figure in use.
- Every product split used for a counted quarter agrees with Humana's documents.
- My counts from all 147 member files match.
- **`products.csv`, row 2023Q4:** the date 25 January 2024 is not supported; the page cited is from February 2025. The annual report of 15 February 2024 gives the same figures in time. No effect.
- **Guidance for 2024 is stale.** On 24 April 2024 Humana raised its member growth outlook, so 113 billion was probably out of date. Perfect guidance for the last three quarters of 2024 would cut its miss from 3.82% to 2.05%, below the hardest rival. That is an upper limit, not a finding.
- **The file date is assumed for all seven counted quarters in 2018 and 2019.** The tables inside were made 3 to 10 days into the month, and the lead is at least 46 days, so the risk is small.

## Wording to fix in results.md

- Open with "Build with caution", not "worth building" by the letter.
- Add the 0.5 million dollar margin, and that we were too high in 11 of 14 April to December quarters.
- "Members match within 0.2%" is true of individual members. Drug-plan counts are 4% to 8% below Humana's own in September 2024 to 2026; I did not find out why.
- "No Humana-named plan sits under another parent" is wrong for October to December 2014 (a CareSource plan). No effect.

I found no figure that rests on a search summary.
