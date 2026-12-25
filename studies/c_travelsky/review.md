# Independent review: TravelSky, half-year airline-system revenue (25 December 2026)

**Verdict I would sign: build with caution, but it cannot be used yet.** The numbers reproduce exactly and the frozen rules give this label. It is a weak caution: the count has not helped since mid-2024, and nobody can run a live forecast until the monthly papers may be opened. Code: `review.py`; output: `out_review.txt`.

## What matches

I re-read all 37 revenue periods and 36 booking counts from the saved HKEXnews papers with a different PDF reader. There were no differences in figures, release dates or second-half subtractions. No year-ago revenue was restated. Every forecast and rival matches: 19 of 22 won, 2.26% against 5.48%, 7 of the last 8.

## 1. Was the count public in time?

**No counted half has solid proof that the same number was out early.** The seven early notices on HKEXnews are all from 2020 to 2023. The halves they prove (January to June 2020, July to December 2020, then July 2021 to December 2023) are not counted. Scored alone, they give 5 of 7 against "last half unchanged", with a miss of 20.2% against 54.5%.

For the 22 counted halves there is only evidence that a paper existed:

| Evidence | Halves | Against last half | Against a year ago x latest growth |
|---|---|---|---|
| A. Listed date and the date in the file name agree | 9 | 8 won, 2.5% v 6.7% | 5 won, 2.5% v 16.4% |
| B. Listed date impossible; file name dated before the results | 6 | 6 won, 1.1% v 5.1% | 4 won, 1.1% v 1.2% |
| C. File name dated January 2015, years after the results; listed date only | 4 (first halves of 2010 to 2013) | 3 won, 3.4% v 3.7% | 1 won, 3.4% v 2.2% |
| D. As C, and the listed date is impossible too | 3 (second halves of 2011 to 2013) | 2 won, 2.2% v 5.0% | 3 won, 2.2% v 3.6% |

`results.md` counts group C as "dated notice" and does not mention the 2015 file dates.

**Does our rule allow these halves?** Read strictly, as "the number we used was itself in print", the rule allows none, and the verdict would be "not testable without permission". I read it more loosely, for two reasons. The brief accepts a dated notice as proof of timing if it is listed. The protocol accepts a later document if a spot-check shows no changes, and 14 of 14 numbers matched. That allows A and B: 15 halves, enough to judge. C and D are too thin to lean on.

A and B alone: 14 of 15 against last half (2.0% v 6.0%), and 9 of 15 against latest growth (2.0% v 10.4%). Caution holds there. If every early count had been 1% too high or too low, we would still have won 18 to 21 of 22 against last half.

## 2. Which rival is hardest?

"Last half unchanged" is the frozen rule's pick, but it is not the real test. "A year ago x latest growth" is.

| Our record against latest growth | Won | Average miss | Middle miss | Label |
|---|---|---|---|---|
| All 22 | 13 | 2.3% v 8.0% | 1.8% v 2.4% | caution |
| Without January to June 2024 | 12 of 21 | 2.2% v 2.6% (16% smaller) | 1.8% v 2.2% | caution |
| Without both halves of 2024 | 11 of 20 | 1.9% v 2.05% (6% smaller) | 1.7% v 2.1% | **skip** |
| Without the three halves whose growth rate uses 2020 to 2023 | 11 of 19 | 1.85% v 2.0% (8% smaller) | 1.7% v 2.1% | **skip** |
| Those three use "a year ago" instead | 12 of 22 | 2.3% v 2.8% (19% smaller) | 1.8% v 2.1% | caution |
| 2010 to 2019 | 10 of 18 | 1.85% v 1.85% | 1.5% v 1.9% | **skip** |
| A and B only, without 2024 | 7 of 13 | 1.4% v 1.6% (16% smaller) | 1.0% v 1.7% | caution |

So caution survives most readings, not all. It never wins 70% against this rival. Without January to June 2024, redrawing the halves at random keeps the caution bar in only 59% of draws.

## 3. Is it still working?

**Not shown.** Since July 2024 it lost all three counted halves to "same half last year", with a miss of 4.3% against 2.7%. With the uncounted half of 2025 it won 1 of 4. All five forecasts since 2024 were too high. For January to June 2026 it pointed to a small rise and revenue fell. Over the last 8 it still leads that rival (5 won, 3.0% v 6.8%), but almost all of that is 2018, 2019 and early 2024. Three halves are too few to call it broken.

## 4. Order of work

- **Proved:** the rules and scorer were committed before the tables and never changed.
- **Not proved:** that no figure had been seen. The papers were on disk 3 to 18 minutes before the freeze, and their text with digits visible from 9 to 11 minutes before. All 36 counts were typed and checked within 65 seconds of it. The hiding rests on the tester's word, which `results.md` should say.
- **No sign of tuning.** The main form is not the best of the three. Putting back the three halves left out for other reasons helps (21 of 25, and 16 of 25 against latest growth). The 0.5 point rule changes one half and no win.

## 5. Problems, most important first

1. **The company's site is moving.** A HKEXnews notice of 30 November 2026 says www.travelskyir.com runs only until 31 December 2026, and ir.travelsky.cn replaced it on 1 December. The study missed this. I did not open the new site. The owner should ask about the company and the new site, not only the old file host.
2. **A company notice was missed.** On 8 August 2025, 13 days before the results, the company said this very revenue line showed "steady year-on-year growth". The notice of 14 February 2025 also said the line grew in 2024. Neither gives a number, so no score changes, but `results.md` should say so.
3. **Group C is described too strongly** (section 1).
4. **The opening gives a wrong reason.** Against the rival in the same sentence, one half hardly matters: 5.5% becomes 5.1%.
5. **`counts.csv` before any push.** Earlier Hong Kong studies kept such volume tables local because of HKEX's terms. This one is committed, and `periods.csv` and `out_first.txt` hold the growth rates. The owner should rule.
6. **The extra rival is still missing.** The frozen file asked for China's passenger totals after a pass. `results.md` says so, but not in the opening.
7. **The count's name changed** from "flight bookings" to "system capacity" in 2019 and "passengers" in 2022. The numbers run on without a break. Worth one line.

**Sources.** The disclaimer is described correctly: it limits liability and says nothing on copying or scripts. The file host was asked once, for its robots file only. I found no user name, local path or email beyond the project's usual commit identity.

## 6. The first 300 words

Mostly plain and correct. A newcomer cannot tell what was beaten in "19 of 22 halves won", what a "miss" is a percentage of, or what "hardest by our rule" means.

## Exact changes needed

1. Replace the verdict paragraph with: "**Verdict: build with caution, but it cannot be used yet.** The forecast was closer than "same as the last half" in 19 of 22 half-years. It missed revenue by 2.3% on average, against 5.5%. We hold it at caution for three reasons. We could not open the monthly papers, so we used the same count as printed later, with the results. In 2010 to 2019, repeating the latest growth rate was just as close. And since July 2024, "same as a year earlier" has been closer in all three counted halves."
2. Table heading: "Same as the last half (the simple forecast with the smallest average miss)". Say above the table that a miss is a percentage of reported revenue.
3. In the evidence table, split the 13: "Dated notice, and the file name carries the same date: 9, 8 won, 2.5% v 6.7%" and "Dated notice, but the file on the site was uploaded in January 2015: 4 (first halves of 2010 to 2013), 3 won, 3.4% v 3.7%". Give the six their record: 6 won, 1.1% v 5.1%.
4. Add there: "No counted half has proof that the number itself was unchanged. The seven checks are all from 2020 to 2023."
5. Under "Company's own numbers" add: "On 14 February 2025 and 8 August 2025 the company said this line had grown, without a number. Both came after our forecast date."
6. Next step 1: "The company moved its site to ir.travelsky.cn on 1 December 2026, and the old one closes on 31 December. Ask the owner about the new site and about media-travelsky.todayir.com."
7. Under "Seen beforehand" add: "The papers were on disk before the rules were fixed, so the hiding rests on our word."
8. Add: "We will not run it live until the monthly papers can be read and it has beaten 'same half last year' again."
