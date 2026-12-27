# Independent review: China Shenhua, quarterly power revenue

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded.*

## Verdict

**Build with caution. I agree with the tester's word.** The electricity Shenhua reports each month cuts the average miss from 6.3% to 4.2%, about a third less than the best easy guess. But it was closer in only 14 of 22 quarters (64%) and in 4 of the last 8, where a pass needs 70% and 5 of 8.

| Grade | Rival | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| **A, the verdict** | average of "a year ago" and "a year ago with the latest growth" | 4.21% | 6.26% | 14 of 22 | 4 | **build with caution** |
| A, with the hardest rival I added | that one, averaged with "last quarter with the usual season" | 4.21% | 5.68% | 13 of 22 | 4 | caution |
| B, our way of using the electricity | electricity x revenue per kWh of the last four quarters | 4.21% | 3.51% | 5 of 22 | 3 | skip |

- **Grade B in plain words:** last quarter's price is not the best price to use. The average price of the last four quarters does better. It would score 17 of 22 against the frozen hardest rival, but it was a side version, so it cannot change the verdict.
- **How much is bookkeeping: nearly all.** Revenue is electricity times price, and the company prints the electricity. Assuming no change at all misses by 9.5%. Adding the electricity brings that to 4.2%. The rest is price, about which the notice says nothing. The result shows that the notice largely settles the number 7 to 73 days early. It does not show that anyone has overlooked it.

## 1. Score rebuilt

- **All 38 quarters match** `out_first.txt` (lead, change, our miss, hardest rival's miss). I rebuilt 10 of the 20 frozen rivals, among them the three hardest; the averages agree.
- **Electricity:** my own reader took month, running total and date from all 88 notices since the one for December 2013. No difference.
- **Revenue:** 41 of 43 papers since late 2015 give the same pair of figures (this year, last year) under the power heading. I read the other two by eye (April 2017, March 2026). Both are right.
- **Subtraction:** right everywhere. The company's own totals a year later give the same October to December figure in 7 of 9 years. In 2021 and 2024 it is 1.7% and 1.9% higher.
- The two raised output targets that the tester's script could not match are in their papers. Only last year's figure is missing there.

## 2. Order of work, and the quarters left out

- **Order in git:** rules 16:04:12, inputs 16:07:33, score 16:09:26 (UTC). The rules file and the first output never changed.
- **What git cannot prove:** the revenue table was on disk 80 seconds after the rules were committed. That no figure was read before then rests on the tester's word.
- **The change to the scorer goes against our side.** With the raised targets, "a year ago with the output target's growth" misses by 8.2%; with the first targets only, 9.1%. It is not the hardest rival either way, and our formula did not change.
- **The left-out quarters were fixed before any score, by a rule on public facts.** The notices of 12 April 2019 and 19 May 2026 say that plants left or joined; both came before the results. The April 2016 paper prints no power revenue. The 10% limit was chosen by someone who knew the electricity figures, but no counted quarter is near it. (The purchase of October 2015 was about 8.6%; it touches only rivals in 2016.)
- **Leaving them out did not help us.** We would have won the three plant quarters and lost the 2016 one.

| Quarters counted | Won | Ours / rival's | Last 8 | Word |
|---|---|---|---|---|
| 22, as fixed | 14 | 4.2% / 6.3% | 4 | caution |
| 25, rival told about the plants by the yearly output target | 17 (68%) | 4.0% / 7.4% | 4 | caution |
| 26, with April to June 2016 as well | 17 (65%) | 4.2% / 7.4% | 4 | caution |

April to June 2016 can only be worked out from a figure printed a year later. January to March 2016 stays out: 4 days of lead, and not printed.

## 3. Rivals that were missing

I committed 17 (`review_candidates.md`, fe8908a) before scoring them. A rival added in review can lower the verdict, never raise it.

| Added rival | Its miss | We win |
|---|---|---|
| Half frozen hardest, half last quarter with the usual season | **5.7%** | 13 of 22 |
| Half year ago with output target, half last quarter with the usual season | 5.9% | 13 |
| Last quarter with the usual season of two years | 5.9% | 13 |
| Last four quarters x usual share of the quarter | 6.4% | 12 |
| **Yearly output target x usual share of the quarter** x newest price | 7.5% | 12 |
| Year ago x output target growth x printed tariff change | 7.9% | 15 |
| Year ago x change in plant capacity x printed tariff change | 7.8% | 15 |
| Year ago x tariff change of the last quarter alone | 8.6% | 16 |
| Year ago x growth in the group's revenue target | 11.0% | 15 |

- **Three are harder than the frozen hardest.** All three say caution, and no added rival says skip. Two weak ones, with misses of 8.9% and 9.2%, would say worth building; they do not count.
- **The output target times the usual share** is better than the tester's three readings of the target, but not hard.
- **Printed tariffs and comments give a rival nothing more.** The comments only name the direction of output and price for months already past.
- **Still missing:** China's monthly thermal power output, other power companies' notices, analysts' forecasts. None is on disk.

## 4. Why October to December is always too low

It is a pattern, not bad luck. Revenue per kWh was higher than in July to September in **all ten years from 2016 to 2025**, also in 2020 to 2023. I split the rise into the printed tariff and everything else.

| | Rise in revenue per kWh | Printed tariff | Everything else | Our miss |
|---|---|---|---|---|
| 2016 | +6.3% | +4.9 | +1.5 | -6.0% |
| 2017 | +6.0% | +2.7 | +3.3 | -5.7% |
| 2018 | +5.7% | +2.1 | +3.6 | -5.4% |
| 2019 | +17.5% | -0.7 | +18.1 | -14.9% |
| 2024 | +6.4% | +3.0 | +3.4 | -6.1% |
| 2025 | +8.5% | +5.3 | +3.3 | -7.9% |

The tariff is printed in whole units, so its part can be off by about one point.

- **A higher tariff** explains about half in a normal year. The papers do not say why it rises late in the year.
- **Winter heat fits part of the rest.** The papers count heat sales inside power revenue but print no figure for them. In 2017 and 2018 "everything else" was clearly largest in the two winter quarters. Since 2024 April to June is about as high, so another part is probably income that does not depend on output, spread over less electricity than in summer. Neither is proven.
- **2019 and 2020 are different.** "Everything else" jumped by 17 to 18 points and mostly fell back in the next quarter, also a winter quarter. So it is not heat. It looks like year-end bookings, but no paper explains it.
- **Capacity payments** (new in 2024, about RMB 5 billion a year) explain at most 0.7 points, if they are paid evenly.
- **The subtraction is not the cause.** Totals printed a year later leave the gap the same or make it larger.

**For the live forecast:** treat it as a floor. Actual revenue was 1.4% to 18.2% above this formula in ten years out of ten, typically about 6%. In this season it beat the hardest easy guess in only 2 of 6. The plants bought in 2026 may behave differently.

A repair is easy to think of: add the usual October to December step of earlier years. It gives 16 of 22 and 3.1%. I thought of it after seeing the misses, so it counts for nothing here.

## 5. The half-year clue: mostly the same evidence

- **Not a new test.** Of its 22 half-years, 9 are made of quarters already counted. The other 13 end by June 2016, and their result has already been seen.
- **Part of the gain is cancelling.** July to September was often too high and October to December too low, so they offset each other inside one half.
- **The 9.2% rival is too easy.** Since late 2016 the first quarter's revenue (or the nine months') is in print when the half-year forecast is made. None of the four guesses uses it.
- **Not worth a test of its own on this company.** The score is known, and new half-years come only twice a year. Another power company with rules fixed first would be a real test. I scored nothing here and did not rebuild the 2.0%.

## 6. Robustness, against the frozen hardest rival

| Quarters | Won | Ours / rival's | Word |
|---|---|---|---|
| Before 2020 alone | 8 of 12 | 4.2% / 6.6% | caution |
| Since 2024 alone | 6 of 10 | 4.3% / 5.9% | too few |
| One win fewer | 13 of 22 | | caution |
| One win more | 15 of 22 | | caution |
| Without our two best (July to September 2017, January to March 2025) | 12 of 20 | 4.4% / 5.6% | caution |
| Any one quarter left out | | | caution, all 22 times |
| With 2020 to 2023 (not counted) | 26 of 38 | 4.8% / 10.4% | caution |

The mean gain is 2.1 points with a standard error of 1.0. A coin would win 14 or more of 22 in 14% of tries. So the smaller miss is probably real, and the share of wins proves little.

## Corrected in results.md

- Verdict, review and grade B at the top; the harder rivals.
- **Two rows said "worth building" and should say caution:** the 25 quarters with the plants put back (18 wins) and the view without October to December (12 of 16). Both lose the 70% if one win flips, and the frozen rule then holds them at caution.
- What October to December does, in place of "guesses".
- The half-year clue no longer "deserves its own test".

## Source rules

No committed file holds a table of the company's figures, a private name or address, or a local path (`commit.sh` holds the public GitHub handle). The figures I typed are in `data/`, which is not committed. A few single printed numbers do stand in committed files (output targets in `fingerprints.txt`, capacity payments, one revenue per kWh for the live forecast).

## Not confirmed

That no revenue was seen before the rules; the exchange's written permission, which the owner reports; the cause of the 2019 and 2020 jumps; how large heat sales are.

## My own limits

I read the tester's code and results before writing mine, so the rebuild is separate but not blind. I read tariffs only through the tester's table, and compared single values with the papers. The split in part 4 was made after seeing the misses.

Forecasts of a reported figure, not investment advice.
