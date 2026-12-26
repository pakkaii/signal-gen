# Toho: do weekly film rankings forecast its monthly box-office takings?

*Tested 26 December 2026. Independently reviewed 27 December 2026 (`review.md`): build with caution stands.*

**Corrections by the reviewer, 27 December 2026:**

1. **The repair of the page reader decides the verdict.** With the reader as first frozen, the same formula misses by 39.1% and wins 37 of 81, a skip. It had mostly read whole-run totals of hit films as one weekend. Putting right only the 14 errors that are plain from their size gives 45 of 81 and 19.3%, again caution. The page texts support all 14.
2. **The list of repairs in `frozen_amendment.json` is not complete.** It leaves out three changes to the reader: how an amount without named days is read, which words make it skip an amount, and that the word for box office must stand before the amount. It also leaves out a narrower way of matching titles to Toho's film lists.
3. **Toho's wording changed.** From the February 2026 notice the figure covers only the Japanese films its department handles. Before that it covered all films the department handled. None of the ranked Toho titles since then is a foreign film, so the signal needs no change.
4. **The next notice has a date:** Toho's November notice gives 13 January 2027.
5. **Release calendar:** that rival was built from titles that reached the top ten, not from a printed calendar. The averages of the last three, four and six months, which the brief asks for, were not named. They miss by 63% to 65%, so nothing changes.

## Verdict

**Build with caution.** Our forecast of Toho's monthly takings missed by 19.2% on average. The hardest simple forecast that ignores the rankings missed by 28.2%. Ours was closer in 47 of 81 months (58%), and "worth building" needs 57. In the last eight months it won 4, where 5 are needed.

The rankings help most when takings jump or collapse. In ordinary months they add little.

**This figure is small for Toho.** Distribution to cinemas is about 12% of group revenue, under the owner's 15% line. The owner asked for the test anyway. It is still a number Toho publishes every month and the Japanese press reports.

**How much is plain arithmetic?** Part of it. The weekly comment gives cinema takings in yen, the same money Toho reports. Weekend amounts printed for Toho's films come to 37% of the reported takings. Filling the gaps brings that to 50%. The rest (weekdays, films outside the top ten) is estimated from the past year. An investor could still learn the size of a month about eight days before Toho prints it.

## What was tested

- **Company:** Toho (9602, Tokyo), Japan's largest film distributor.
- **Figure:** monthly takings of the films handled by Toho's own distribution department, as first printed in its monthly notice. Films released by its foreign-film companies, Toho-Towa and Towa Pictures, are left out.
- **Signal:** the weekly top-ten comment of Kogyo Tsushinsha, a trade publisher. It names the ten films, gives weekend yen for two to four of them, and usually names the distributor.
- **Months:** 81 counted, March 2016 to December 2019 and January 2024 to November 2026. The years 2020 to 2023 are not counted, and we did not score them.

**Formula, fixed before any monthly figure was opened:**

1. Add up the weekend yen of Toho's films over the month. A film without printed yen gets a value from its rank, between the films printed above and below it.
2. Multiply by the past year's ratio of reported takings to that same sum.
3. Use only pages posted at least five days before Toho's notice.

## Results

Average miss, as a percentage of the reported figure:

| Forecast | All 81 | 2016-19 (46) | 2024-26 (35) | Last 8 | Our wins (81 / last 8) |
|---|---|---|---|---|---|
| **Our formula** | **19.2** | **22.8** | **14.4** | **14.9** | |
| Three-year average of the month, blended with last month × usual season (hardest) | 28.2 | 31.5 | 23.7 | 23.0 | 47 / 4 |
| Last month × usual season | 32.4 | 34.3 | 30.0 | 31.0 | 53 / 6 |
| Average of the month, last three years | 35.1 | 37.6 | 31.7 | 29.1 | 51 / 5 |
| Average of the month, last two years | 37.6 | 36.8 | 38.7 | 44.5 | 51 / 6 |
| Release calendar: number of new Toho films, plus last month | 38.6 | 38.4 | 39.0 | 46.3 | 63 / 5 |
| Same month a year ago | 41.1 | 36.2 | 47.6 | 88.4 | 52 / 6 |
| Year ago × latest three-month growth | 44.5 | 39.4 | 51.2 | 59.1 | 54 / 4 |
| Last month | 54.1 | 57.8 | 49.3 | 76.4 | 67 / 8 |

All 33 simple forecasts are in `out_first.txt`. One of them uses the takings of Toho's own cinemas. Those come out a few days earlier, and in some months of 2016 to 2019 they were in print by our cut-off. It did not come first.

**Second grade: do our extra steps earn their place? No (skip).** A shorter form does better: last year's figure × the growth of the weekend sum. It missed by 15.8%, and our full formula beat it in only 28 of 81 months. Against the hardest simple forecast that shorter form won 51 of 81, also caution.

## Where it helps

| Months | Our miss | Hardest simple forecast | Our wins |
|---|---|---|---|
| 27 biggest moves on the year | 16.7 | 41.6 | 21 of 27 |
| Other 54 | 20.4 | 21.5 | 26 of 54 |

It called the right side of last year's figure in 66 of 81 months. The hardest simple forecast did so in 55.

## How solid it is

- **One win flipped:** still caution. **Any single month removed:** still caution.
- **Without the ten months whose figures we had seen in project notes:** 40 of 71, 19.8% against 27.3%. Still caution.
- **Harder rivals built afterwards:** we joined every pair of simple forecasts, 1,056 blends. The best missed by 26.7%, and we won 44 of 81 against it. The worst case for us was 41 wins, just over half.
- **Eight misses were larger than 40%.** For about six in ten weekly entries of a Toho film no weekend yen is printed, so the value is guessed from the rank. The guess is too high when only the top film's yen is printed.

**Main doubt: we set the week wrongly.** We counted a weekend as the end of a Monday-to-Sunday week. Films open on Friday, so part of an opening was placed before the film was showing. On average our forecast was too high in April and July and too low in October and November.

A side version fixed beforehand counts Friday to Thursday instead. It missed by 14.3% and won 57 of 81 and 5 of the last 8. That would just reach "worth building", but one flipped win would undo it. By our rules a side version cannot lift the verdict. It should be the one followed from here.

## When the pages were in print

The newest page used was posted 7 to 11 days before Toho's notice, usually 8 or 9. Notice dates come from Toho's own news list, and page dates from the page addresses. Neither has been checked against an outside record. *(Reviewer, 27 December 2026: the date printed on each of the 465 pages agrees with its address.)*

Waiting until three days before the notice changes nothing. Stopping 14 days before gives a miss of 20.6%.

Toho also announces when a single hit passes a round sum. That is an early disclosure by the company, but only for its biggest films. The weekly comment often repeats it, and we did not use it.

## Next live forecast

**December 2026.** Toho's notice is due on 13 January 2027 (*corrected 27 December 2026; it said "likely around 12 to 14 January"*). With pages up to 21 December:

- our formula: about **28.8 billion yen**
- Friday-to-Thursday version: about 29.1 billion
- last year × growth: about 43.8 billion

The gap is wide because last December's takings were unusually large next to its weekend sum, and the third version carries that over. Two more weekly pages are due before the cut-off, and the forecast should be redone with them.

## Sources and terms

- **Kogyo Tsushinsha** (www.kogyotsushin.com): no robots file. Its terms forbid altering or imitating the material "for purposes other than non-commercial and personal use" (our translation) and do not mention scripts. The owner ruled this is private use. 465 weekly pages were read, and every one had weekend yen for at least one film. The tables stay on this computer.
- **Toho** (www.toho.co.jp): robots file open, ordinary copyright terms. The figures come from 165 monthly notices. Two more months, February 2018 and May 2020, come from later notices because their links lead elsewhere. All printed growth rates agree with the figures a year earlier, so we saw no sign of restatement.
- Only fingerprints of the tables are published (`fingerprints.csv`).

## Order of work and slips

- **Commits (UTC, 26 December):** rules and scorer 14:42; inputs 16:26; first score 16:28.
- Between the rules and the score, the page reader was repaired several times, using page text and, by the tester's account, never a reported figure (*reviewer: 34 of Toho's notices were on this computer before the rules were committed, and all of them by 15:14 UTC, so git cannot prove it*). Most of the changes are in `frozen_amendment.json`. No formula or rival changed.
- Toho's film list could not be read in ten notices of 2015-16. The distributor printed in the weekly comment was used instead.
- Versions using the signal: 13, all fixed beforehand. `checks.py` came after the score.

Forecasts of a reported figure, not investment advice.
---
*Note, 27 December 2026: before publishing, tables and lines that show a company's own figures period by period were taken out of tonight's folders and commits. They stay on our computer. No score changed. Commit ids quoted in these pages are the ones on our computer; [this list](../commit_ids_2026-12-26.csv) gives the published ones.*
