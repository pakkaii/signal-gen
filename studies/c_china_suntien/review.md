# Independent review: China Suntien (26 December 2026)

**I disagree with the word: skip, narrowly.** The sums are right. Against the 25 forecasts named beforehand the score is caution: 22 of 35, 9.99% against 11.80%. But a plain forecast without wind was left out: half of the hardest named one, half of the second hardest. It misses by **10.83%** and we win **17 of 35**. Caution needs a miss 10% smaller (ours is 7.7%) and at least half the months (18). It fails both.

The wind does say something about these farms. What is not shown is that it beats careful simple arithmetic by enough.

Numbers come from `review.py` (own code, does not use `score.py`) and are in `out_review.txt`.

## 1. The rival: fair, or hindsight?

**Fair enough to decide, for four reasons.**

- **It is the plainest possible join.** One half is the neighbour China Longyuan's growth (with its fallback). The other is the average of the same month in three years. No weight was tuned: any weight from 0.4 to 0.6 gives skip.
- **The test's own rules asked for it.** Point 4 of the round's brief: "Combine the named simple forecasts before the freeze", written because a verdict had just fallen for this reason. The test named three half-and-half mixes, but none with the three-year average, although the idea's checker had called the two- or three-year average with farm growth "the one to beat".
- **Other ordinary joins say the same.** Growth over six months was named for one year, but not for the averages of two or three years. As the fallback to Longyuan these give 10.98% and 10.92%. With growth over four months and three years: 10.85%. Against each we still win 20 or 21, but our miss is only 8% to 9% smaller.
- **Same treatment as before.** Yamato Kogyo, Saga Furs and the revenue bridge all fell to skip when a plain forecast or free step that had been left out was put in after the score. On the other side, MTR kept a caution although some later rivals would have given skip.

I do not rest the ruling on the tester's 10.62% mix. That one is the best of 300.

**The other side, plainly:**

| What I tried after the score | Tried | Miss under 11.10% | Gives skip |
|---|---|---|---|
| Tester's own extra mixes | 8 | 1 | 1 |
| Every half-and-half pair of the 25 named rivals | 300 | 5 | 8 |
| Joins: 1 to 3 years, six growth choices, with or without Longyuan | 51 | 3 | 3 |
| Average of the 3, 4, 5, 6, 8 or 10 hardest | 6 | 2 | 2 |

- Most mixes leave caution standing. Tegma's review found the best of 4,060 averages and it still gave caution, so the question did not arise there.
- "The two hardest" is known only after the score. So is "the hardest" in our frozen rule, so I count this the same way.
- Picking by past record only, with no hindsight, the rival is weaker: 12.0% to 14.8%, caution in 4 of 5 versions.
- Against the plain mix, leaving out one month gives skip in 29 cases and caution in 6. Drawing the months again at random reaches caution 34% of the time (66% against the named rival).

So skip is thin, as caution was. If the owner wants only rivals named beforehand to count, the word is caution.

## 2. The caution rule and the last 8

- **The last 8 cannot lower caution.** "5 of the last 8" belongs to "worth building" only. Close precedent: China Longyuan kept a weak caution with 3 of 8 and 19.0% against 11.9%. Here: 3 of 8, 12.35% against 10.86%. The weakness must be shown, and it was.
- **It is longer than 8 months.** From November 2024 on: 13 of 25, 10.83% against 11.06%. Taken alone that is skip. The lead comes mostly from the first ten months.
- **Against the named rival:** one win flipped leaves caution (21); it takes five. Any one month removed: caution every time, though once by a hair (our miss 10% smaller). Any two removed: skip in 31 of 595 pairs.

## 3. Was the wind in print?

**Not for 26 of the 35 months.** The server dates each file. Those for January 2021 to December 2025 were written on 10 February 2026. January 2026 is dated 6 March, a month after its forecast date, and April 2026 one day after. The draft named only 2024 and 2025. A date shows the last writing, so an earlier copy cannot be ruled out.

| Months | Won | Our miss | Named rival | Plain mix |
|---|---|---|---|---|
| File there in time (9) | 4 | 12.1% | 10.5% | 11.7% |
| File not there (26) | 18 | 9.3% | 12.2% | |

Nine is too few for a verdict, but the live months are the weak ones.

**An older record was in print.** NOAA's earlier wind maps (NCEP reanalysis 1) were kept up to date. A NOAA file list saved by another study shows the 2023, 2024 and 2025 wind files each finished within five days of year end, and the 2026 file stopping on 19 March. But that is a different, coarser map, not the same record. **Nobody has scored it.** Bermaz Auto's young register was handled the same way: verdict not changed for this reason alone, warning near the top. I moved ours there.

## 4. Rebuild and sources

- **Score:** all 25 rivals, the main formula and the second grade match. The old quarters match too.
- **Notices:** my script read 79 of the 91 again with another page layout, and they match. I read the other 12 by eye, because their tables are jumbled (nine are from 2017 to 2019; the others are October and November 2022 and July 2024). All agree. I also compared eight more by eye: July 2020, February 2021, January 2023, February and November 2024, May 2025, August and October 2026. All agree.
- **Dates:** all 91 match the date in the link.
- **Quarter-end months:** all 25 subtractions match. Those 11 counted months: 7 won, 7.2% against 8.3%. Without them: 15 of 24, 11.3% against 13.4%, caution.
- **Wind:** the index was built again from the 131 saved map files, no difference.
- **Farm sizes:** the city split is in the 2019 annual report, so in print long before. It was not updated for farms added since. The yearly group sizes match the reports, and each was used only after the report date in the frozen file (I did not check the April 2023 date).

## 5. Old quarters

April 2017 to 2019: 18.3% against 15.7% for "same quarter last year", 5 of 11 won. It was said, but only under "Main doubt". Moved to the top.

## 6. Exchange permission and files

- Permission is reported by the owner and not seen, and `results.md` says so.
- **No output figure of Suntien or Longyuan is in this folder's git history.** The fingerprints match the local tables.
- `out_first.txt` prints percentage misses by month. They do not show the output or its growth. With the public wind file someone could try to work back, but the notices are public anyway. **Later:** the main session took the monthly misses out before publishing, to be safe.
- Earlier studies were looser: `c_longyuan` publishes its revenue table with links, and `manual_volumes.json` there holds typed output for three months although its results say the output table stays local. For the main session to look at.
- Order: rules, inputs and score are separate commits and were never changed. Inputs and score are 58 seconds apart, less than the brief wants. The notices were on disk before the freeze, read with digits hidden on the tester's word.

## 7. What is worth keeping

For information only, chosen after the score: with two years as the base the formula misses by 8.9% and beats even the plain mix by 18% (21 of 35, caution numbers). Half our formula and half the plain mix gives 8.6%. So the wind adds something. A fresh test should fix the two-year form, name the plain mix as rival, and use only months from December 2026 on.

## Corrected in results.md (marked there)

Verdict and reason; months whose file was not in print; old quarters moved up; weakness since November 2024; the next forecast is for watching only.

No web requests and no Quartr calls were made.

Forecasts of a reported figure, not investment advice.
