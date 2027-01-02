# Independent review: Qinhuangdao Port, quarterly revenue from its own tonnes notice

2 January 2027. I did not make the study. Script: `review.py`, output: `out_review.txt`.

## Agree: build with caution

Both measures come out the same with a script written from the frozen rules. The main forecast matches the tester's file in all 37 quarters.

| 21 counted quarters | Ours | Hardest easy guess | Closer | Last 8 | Word |
|---|---|---|---|---|---|
| Share of the quarter itself | 3.25% | 4.40% | 13 of 21 | 6 | caution |
| Share of the average quarter | 3.26% | 4.45% | 13 of 21 | 6 | caution |

Two things results.md did not say. Against the hardest *single* easy guess (4.53%) we are closer in only 11 of 21, with 5 of the last 8. One of the 432 named guesses, taken alone, would make it a skip, because we win fewer than half against it.

## Harder easy guesses

I listed 162 more and committed the list before scoring it (c1e7c7c): longer averages, middle values, smoothed levels, usual season over more years, trend lines, missing half-and-half mixes, blends of all named guesses, last quarter's fee x year-ago tonnes, and the older tonnes without the associate's port.

- **None is harder than the frozen one.** The best new one misses by 4.60%.
- Our form would be a skip against two of the 162, because we win only 10. Both miss by more than the frozen rival, so they do not set the word.
- **Averaging more guesses** (added after the first run): the 3, 4, 5, 8, 10 or 20 hardest together miss by 3.85% to 4.42%. Still caution each time. The closest is the average of five: 11 of 21.
- **Picked with hindsight:** the best new guess averaged with the frozen rival misses by 3.80% and we win 10 of 21, a skip. But of all 176,121 pairs only 0.8% do that. The tester's harder pair is one of those few. I do not lower the word for it.
- **Yearly plan or guidance:** I fetched the three yearly reports the tester had not read (2019, 2020, 2022). With those, every report from 2016 to 2025 is covered. The plans are words only, so half guidance cannot be scored.

## How fragile

- Any one quarter out: still caution. Any two out: caution in 209 of 210 pairs. The one exception is the two best quarters (3.47% against 3.84%, 11 of 19, skip).
- 2017 to 2019: 5 of 10, and our miss is larger (4.5% against 3.7%). From 2024: 8 of 11, 2.1% against 5.1%. **The whole lead comes from 2024 on.**
- **October to December:** 0 of 5 in the counted years, but 4 of 4 in 2020 to 2023 (2.1% against 8.0%). Ours was too high in 3 of the 5 and too low in 2, so there is no steady lean to correct. I would not call it a proven seasonal fault.
- **Luck:** the lead over the hardest guess would appear by chance about one time in six to eight (19% by counting wins, 12% by size). With 2020 to 2023 included it is 25 of 37, or 2%, but that was looked at after the score.
- **The tonnes do carry information.** With the tonnes moves handed to the wrong quarters, a miss this small almost never appears (under 0.01%). What is unproven is the size of the gain.

## Inputs

- **The two misread inputs:** I ran the first commit's reader again and got its exact fingerprint. Only two rows changed, both half-year papers, where the line below revenue had been read (0.1% to 0.2% off here). The output files were first created 30 seconds after the correction, so no sign of an earlier score.
- **Revenue:** all 40 papers, both columns, read again with another program: same to the last digit.
- **Tonnes:** all 41 notices, by cargo and by port, both columns: same.
- **December quarters:** seven yearly reports (2019 to 2025) print the four quarters themselves. All agree with year less nine months. Those of 2017 and 2018 rest on the subtraction.
- **Goods, rent and building:** lines outside cargo services are under 0.5% of revenue, apart from "others" (tugs, tallying), 1% to 5%. No building revenue found.
- **Timing:** every notice came 13 days or more before its paper. Rules were committed 20 minutes before the inputs.

## The associate's tonnes

- Up to mid-2017 the "Caofeidian Port" row was entirely the associate. Later it also holds a coal terminal that is a subsidiary, so the notices no longer split it. The row is about 30% of all tonnes, mostly ore.
- It matters little. Whole port left out: 3.3%, 11 of 21. Ore counted by Huanghua's tonnes only, which the group does own: 3.4%, 13 of 21. Both caution. It does not explain the weak years before 2020.

## The purchase of autumn 2026

From titles in the saved list only; I opened no paper. On 20 October 2026 the company announced an intent agreement. On 3 November it announced a "major and connected transaction": stakes in target companies, paid partly in new shares.

- "Major" under Hong Kong's rules means at least one size test of 25% or more, so the 5% rule would very probably apply. From the quarter of completion, four quarters would not count.
- The seller is a connected party. Past figures may then be restated, which also stops a quarter from counting. New ports in the tonnes but not in the last four quarters of revenue would break the ratio.
- Completion date and revenue size are not in the saved papers. **Check both before any live forecast.**

## Mistakes corrected in results.md

1. "No year-ago revenue or total tonnes was ever restated" is not exact. Three revenue figures and one tonnes total differ, by less than 0.03%. The same sentence in `frozen_amendment.json` stays as it was. No effect.
2. "Reports for 2019, 2020 and 2022 were not read": now read, no number.
3. October to December called the weak spot without the 4 of 4 in 2020 to 2023.
4. The doubt about the associate now has a size.
5. "Draft, not yet independently reviewed" replaced.

## Privacy

Every tracked file and all commits of the folder were searched. No company figure by period, no signed miss by period, no leave-one-out line by period, no name or address. **Nothing to clean.**

## My own slips and limits

- My first run used a stand-in for one past quarter that was in print, which gave 4.39% instead of 4.40%. Fixed; the list of guesses did not change.
- Three requests to hkexnews.hk, 10 seconds apart, no Quartr. They are logged in `data/review/`, not in `requests_log.csv`.
- Not tested: national port and coal totals, analysts' forecasts.
