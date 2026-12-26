# Independent review: Tallinna Sadam, Passenger harbours (26 December 2026)

**I agree: build with caution.** 9 of 15 quarters, average miss 2.18% against 3.26%. The largest doubt, when the ferry fees rose, can be settled, and it is settled in favour of the tester's reading. It stays a thin result: two flipped wins make it a skip.

Script: `review.py`, written from the frozen file without the tester's code. Output: `out_review.txt`.

## 1. When did the ferry fees rise?

The hardest simple forecast is the year-ago quarter x the change in published fees. The tester knew that ferry fees rose 4.1% between April 2024 and mid 2026, and guessed two equal steps. **The guess is right as far as print can show, on three grounds:**

- **The contract.** The company's own report for Q1 2022 (May 2022, already on disk) says that the court settlement with Tallink cut ferry fees by 10% from 1 March 2022 for all ferry operators, for 10 years, and that "Starting from 2025" they may be indexed to consumer prices "to the extent of 2%". So 4.1% in one step was not allowed. Two steps of 2% make 4.04%. The next printed step, on 1 April 2027, is again 2.0%.
- **The money.** Passenger fees per passenger, against a year earlier: +0.5% in Q1 2025, then +2.0%, +1.9%, +2.1% and +1.9%, then +2.6% and +2.7% from Q2 2026. That is one step in spring 2025 and a second in spring 2026.
- **The words.** The reports speak of higher fee rates in Q2 2025, and again of higher vessel dues rates in Q2 and Q3 2026.

An outsider had the contract limit from May 2022, and the port promises a month's notice of new fees. So the two-step reading was the natural one at the time.

| Timing of the 4.1% | Hardest forecast's miss | We won | Word |
|---|---|---|---|
| **Two steps of 2%, 1 April 2025 and 2026** | 3.26% | **9** | **caution** |
| Steps on 1 March, or on 1 January | 3.23%, 3.19% | 9 | caution |
| All in April 2026 | 3.25% | 9 | caution |
| All in April 2025 (breaks the contract limit) | 3.29% | 7 | skip |

In the shares I tried, the word turns at a first step of 75% of the rise (3.1%), and not at 70% (2.9%). Both are above the 2% limit. Had the timing stayed open, our precedent (Saga Furs) would give the lower word, skip.

**What I could not open:** the 2025 price list. I did open one the tester had not found, valid from 1 April 2026 (file of 25 February 2026). It shows the ferry rates at the higher level but not the old ones, so alone it does not date the step.

**2024 is also cleaner than the tester wrote.** Ferry fees could not be indexed before 2025, so "no change" is right for them. For 2019 the reports say passenger fees fell in proportion to passengers. Only the 2019 and 2024 cruise and cargo fees remain unknown. If cruise dues had risen 5% in both years we would win 10; at 10%, another forecast is hardest and we win 8. Still caution.

## 2. The three quarters of 2018

**Leaving them out is right.** None of the four 2017 reports has a segment table, so the year-ago quarters were first printed in the reports to be forecast. The rule was in the frozen file.

**For information, it matters:** put back with those later figures, the count is 10 of 18, 2.65% against 2.90%. That is only 9% smaller, so the word would be skip. Q2 2018 does it: ours missed by 9.0%. The draft gave the three misses in `out_checks.txt` but not this consequence.

## 3. How firm is it?

- **Each quarter removed, rival picked again:** caution 14 times. Without Q3 2024 it is 6 of 14, a skip.
- **One flipped win:** 8 of 15, caution. **Two:** 7 of 15, skip.
- **Smallest winning gap:** 0.6 point (Q3 2025). Smallest losing gap: 0.1 point (Q1 2024).
- **Last 8:** 6 won.
- **Harder forecasts nobody named:** I tried every pair of the 21 single forecasts. Thirteen pairs are at least as hard; the hardest misses by 3.02% and we win 9. All thirteen give caution. The lowest count among the six hardest is 8.
- **Weight of a cruise call:** 6 to 12 gives caution. 4 gives 11 wins, but it was not the frozen weight.

## 4. The two other forms with 11 wins

"Counts x published fees" (1.79%) and "ship calls only" (2.36%) both reproduce. **They cannot change the verdict,** for two reasons:

- The owner's rule ties it to the main formula fixed beforehand, and neither was that.
- They would not have passed anyway. The frozen file holds a pass at caution if one flipped win breaks it. 10 of 15 is 67%, under the 70% needed. The draft's "would have passed" was wrong.

Wording for a live follow-up, to be fixed before the next counts: *"The main formula decides. 'Counts x published fees' and 'ship calls only' are written down beside it, each against the same simple forecast. They were picked out after we had seen 15 results, so those 15 do not count for them. Only quarters reported after today do, and at least 12 are needed before either gets a verdict of its own."* At four a year, that is about three years.

## 5. Rebuild and timing

- **Reports:** all 27 reports from 2018, 2019 and 2022 on read again from the PDFs: 162 segment values, no difference. For all 11 counted quarters that are not first quarters, the single-quarter figure is also printed in the management report's own table. First quarters need no subtraction.
- **First prints:** each figure is from that quarter's own report.
- **Counts:** 31 files, no difference. Reprints a year later changed three values slightly (Q1 and Q2 2022, Q3 2023), none a counted quarter's own.
- **Dates:** 10 of the 11 notices from 2024 on also print "preliminary as of" a day, always on or one day after the stamp inside the file, and always before the forecast day. The web server agrees. For Q1 to Q3 2019 only the stamp inside the file exists; for Q4 2019 the web server confirms it.
- **Results days** match the raw exchange stamps. Shortest lead 28 days, middle 30.
- All 42 rivals rebuilt. Every miss in `periods.csv` matches.

## 6. Partly seen quarters

Without Q1 2019, Q1 2025 and Q3 2026: 7 of 12, still caution. Picking the rival again makes it slightly harder than the draft shows: 2.35% against 2.72%, not 2.78%. Twelve is the least our rules allow.

## 7. Slips

- **Rules and inputs were committed 32 seconds apart.** The input script came with the second commit and is too long to have been written in that time, so it was almost certainly ready before the rules were fixed. It prints checks only, no figures. I found no sign of an early look, but cannot rule one out. The tester admits the timing.
- **The fee guess was left open** although the answer was in a report already on disk.
- **Mine:** my first request for the April 2026 list lost the file to a path mistake, so I asked twice, 31 seconds apart. Both are in the log.

## Corrected in results.md

The weak spot and doubt 3 (fee timing), the list of price lists found, the 2018 information, the rival after leaving out the seen quarters, "would have passed", and the heading. No score was changed.
