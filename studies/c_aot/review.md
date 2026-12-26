# Review of the Airports of Thailand test (26 December 2026)

**My verdict: skip for the formula as tested.** The traffic signal itself is good, and the year-ago version deserves its forward test.

- **The arithmetic is right.** I rebuilt every score with my own code (`review.py`, `out_review.txt`). All match.
- **A rival was left out.** The test had a rival "halfway between year ago and last quarter, each x total passengers". It never gave that one the change in charge, though it gave it to both halves. With it, the rival misses by 2.38% against our 2.40%, and ours is closer in only 15 of 35.
- **Read by the letter of the frozen file, the answer is still "caution".** That file did not list this rival.

## Why I say skip

Rule 2 of the brief was in force before the rules were frozen: rivals must get every free step of arithmetic our formula has. The charge step is such a step. Three plain forecasts turn the verdict:

| Forecast | Miss | Ours closer | Last 8 | Result if hardest |
|---|---|---|---|---|
| Hardest rival named: last quarter x total passengers x charge | 3.05% | 22 of 35 | 4 | caution |
| Last quarter x international passengers only | 2.96% | 15 of 35 | 5 | **skip** |
| **Halfway, with the charge step** | **2.38%** | **15 of 35** | **3** | **skip** |
| Last quarter x international passengers x international charge | 2.31% | 15 of 35 | 6 | **skip** |

- The second line was in the first score file. The frozen file called it "part of our own idea", so it did not count, and `results.md` did not show it. Rule 18, added later, would make it a rival.
- The third uses total passengers only, so it is not our idea in disguise.
- The project changed Deutsche Telekom to skip for the same reason. The same treatment here gives skip.
- **How firm is it?** Against the halfway rival it is skip whichever quarter or year is left out. The two misses are equal for practical purposes. The point is that the split and last quarter's ratio earn nothing over it.

**I found the halfway rival after the scores.** I tried 12 extra forecasts, plus two readings of a newspaper report. Five of the 12 beat the hardest named rival, and each would give skip. Four of those five use the international and domestic counts apart, so they are closer to our own idea. The halfway rival is not.

## The key question: year ago, without the split

Yes, it was in the rival list: "year ago x total passengers x change in charge". It missed by 3.19%. The main formula is closer in 19 of 35 and 4 of the last 8. That alone gives caution. So no year-ago rival **in the frozen list** beats the main formula. The one with the split does (1.09%), and it was named as a side version, which the rules allow.

## How good is the signal itself?

"No traffic" means the best forecast that uses only past revenue. The harder one also knows the change in charge.

| Forecast | Miss | Against best named no-traffic (7.10%) | Against best no-traffic with charge (6.48%) | Against hardest named rival | Against the halfway rival (2.38%) |
|---|---|---|---|---|---|
| Main formula | 2.40% | 26 of 35, last eight 4: caution | 26, 4: caution | 3.05%: 22, 4: caution | 15, 3: skip |
| **Year ago, with split** | **1.09%** | 30, 6: worth building | 29, 5: worth building | 3.05%: 29, 7: worth building | 24, 6: caution |
| Year ago, no split | 3.19% | 25, 6: worth building | 26, 6: worth building | 3.05%: 19, 5: skip | 15, 5: skip |

- **Only the main formula can earn a verdict.** The year-ago form with the split was named as a side version. Choosing it now would be choosing after the score.
- **It is still strong.** Against the halfway rival it is one quarter short of the 70% needed (24 of 35; 25 needed). Drawing the quarters again at random, its lead over that rival is 0.7 to 1.9 points in nine draws of ten.
- **Passenger counts clearly help.** They cut the miss from about 6.5% to between 1% and 3%.
- **It is a sum, not foresight.** The company publishes the count and the charge is law. Analysts can do the same.

## One change at a time

| Change to the main formula | Miss |
|---|---|
| As tested | 2.40% |
| Year-ago quarter in place of last quarter | 1.09% |
| Halfway between those two | 1.44% |
| International passengers only | 2.31% |
| No split | 3.05% |
| No charge step | 3.11% |
| No split, no charge step | 3.73% |
| No ratio (half the passengers x charge) | 20.5% |

**The wrong base was avoidable.** The company books more per counted passenger in January to March than in October to December, every year. The project's own protocol says to use the ratio of the same quarter a year earlier when a ratio is seasonal.

**Leaving things out, named rivals only:** caution whichever quarter is dropped; skip without 2014 or without 2024. This matches the test.

## The other checks

1. **Charge revenue: no errors.** I read all 53 papers by program, and looked at the printed table for every quarter from December 2012 on. Each growth rate printed beside the figure fits. Each figure agrees with the year-ago column a year later, within 0.05 million baht. Quarters are correctly taken as year to date less the earlier part.
2. **Passengers: no errors.** All 53 quarters match, and so does the split.
3. **Order of work: sound.** The rules and scorer have not changed since the first commit. The first score is unchanged and runs again to the same numbers. The revenue papers were downloaded after the rules, except four opened earlier with digits masked, as disclosed. I found no choice made after the score. The inputs were committed one second before the score, so nobody paused to look at them.
4. **Charge dates and amounts: proven.** The company's own presentations print all three steps with their dates.
5. **Traffic dates: proven for 31 quarters,** 14 to 39 days before the results.
6. **The last four rest on an assumption.** The counts come from papers printed after the results. The dashboard label "2026 (November)" was offered as support. Fiscal 2026 ended in September, so it may mean November 2025; I corrected this. Without those four, against the halfway rival: 2.34% against 2.51%, 14 of 31, still skip.
7. **Dropping the last month hardly matters.** Using two months' yearly growth, the main formula misses by 2.80% and the year-ago form by 1.72%. The year-ago form still beats every rival in the list. That gives roughly a month more of lead.
8. **A company forecast was missed.** On 2 February 2026 the president spoke of 130 to 135 million passengers, up 3% to 6%. The headline sat on a page the test had saved. For January to March it missed by 0.2% against our 4.9%; for the next two quarters it was far worse than ours. It changes nothing in the verdict.
9. **The ticket-date side version looks lucky.** On the year-ago quarter it reads 3.9% and 5.8% too low in the two 2026 quarters. Its live number, about 11,000 million baht, should not be trusted.

## Access and privacy

- **Requests:** at least 10 seconds apart on every host. The one refusal (the aviation authority) was not repeated. The Quartr calls have no times, so their spacing cannot be checked.
- **Robots and terms:** nothing read was barred. The investor site shows no live terms page; a "Terms of Service" label sits in hidden code with no link. The newspaper page is outside the paths its robots file bars.
- **Committed tables:** revenue and passenger counts typed or read from the company's public papers. I found no term against it.
- **Private details:** none in the committed files.
- **This review:** one web request (the newspaper page above, logged), no Quartr calls.

## The live forecast

`forecast_live.py` runs and gives the numbers in `live_whatif.txt`. The rule was written before any October to December 2026 revenue existed. It is sound, with four gaps to close **before January's results**:

- **Add the stronger rivals** to `forward_test.json`: the halfway rival with the charge step, and year ago x international passengers x international charge (1.35%, the closest shorter form of the side version). I did not edit the frozen file.
- **It prints but saves nothing.** The forecast must be saved and committed before the results.
- **The dashboard must be read by hand.** Nobody has yet shown that December's count appears before 12 February.
- **Check for a new charge on transfer passengers.** The company said in February 2026 it wants one. It would break the formula.

## Corrected in results.md

Each is marked: the forecasts that do as well as ours, the dashboard label, the missed company forecast, the ticket-date claim, and the score without the last month. The verdict line is unchanged.
