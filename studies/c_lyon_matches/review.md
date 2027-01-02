# Independent review: Lyon's matches and its owner's quarterly revenue

2 January 2027. By a reviewer who did not make the study. Own code: `review.py`, output `out_review.txt`.

## Verdict

**Agree: skip.** The word holds on both measures, with and without one-off money, with each quarter left out in turn, and in every neighbour tried. No error was found that works against the idea and would change the word.

| 19 quarters outside 2020 to 2023 | Ours | Hardest simple forecast | Won | Last 8 |
|---|---|---|---|---|
| Share of the quarter itself | 35.8% | 28.7% | 8 of 19 | 4 |
| Share of the average quarter | 38.1% | 30.1% | 8 of 19 | 4 |
| Same two, one-offs out | 23.6%, 24.2% | 17.8%, 17.8% | 8 of 19 | 4 |

These equal the study's numbers. The hardest forecast is the same too: half the free fixture step, half last quarter. All 34 quarters built from the cumulative figures match `lines.csv`.

## The three admitted points, from the git history

1. **Rule committed before the gate was fully checked (93592cd).** It could not change the word. The gate only asks whether there are enough quarters, and there are (19 against 12). Fixing the rule early protects the order.
2. **Amendment written with revenue on screen (0c09e5b).** It did change what the test can say, but not in favour of the idea. Under the frozen demand (all eight quarters before on file) only 10 quarters remain, which is "too few"; there ours misses by 52% against 38%. The amendment turned "too few, and losing" into "skip". Counting half-years as on file gives 14 quarters, also skip. The view without one-offs cannot raise the word, because the lower word counts.
3. **One scorer line changed after the inputs commit (9ea0c57).** No effect. Without it the script stops at ten cancelled matches of 2020 that have no date. No played match is dropped by it.

The git history shows the order of commits. It cannot prove that no score was run before the inputs commit: the first score was saved 18 seconds after it. With a skip, that matters little.

## Documents opened

On disk: the notices of February, May and October 2015, May 2016, November 2016, February 2017, November 2018, May and July 2019, February 2020, November 2025, May 2026 (two) and July 2026. On Quartr, two calls: [nine months to March 2024](https://web.quartr.com/m/sources/s54861658323) and [the year to June 2024](https://web.quartr.com/m/sources/s68110306940).

- **Totals, ticket and TV lines:** every figure compared agrees with `cum.csv`. From May 2019 to February 2020 the notices print no line without player sales. The study subtracts player sales from the total, which is right.
- **Same definition?** The name of the line is the same; its contents changed, as results.md says. Confirmed in the notices: sponsors counted gross from January 2016, US club bought January 2020 and sold June 2024, women's team sold February 2024, arena open November 2023 and sold June 2024, hospitality moved into tickets from July 2025.
- **One-offs:** 16.5, 23.5 and 50.0 from the league's deal and 26.9 for the licence are all named by the company.
- **Comparatives:** 16 of the 39 cumulative figures come from the notice a year later. Scoring only the 13 quarters built wholly from first prints also gives skip (22.6% against 18.6%).
- **Dates:** the notices of November 2025, 13 May and 28 July 2026 carry the dates given. The notice of 27 March 2026 is not on disk; its date is known from a later notice that refers to it.

## Match counts

- All 274 league and European matches of six seasons (2014/15, 2015/16, 2016/17, 2018/19, 2024/25, 2025/26) were looked up again in the saved pages with separate code: date, home or away. All agree.
- The company's own counts agree for nine periods: July to September 2015, 2016, 2017, 2018, 2024 and 2025, January to March 2016, and July to December 2024 and 2025.
- One European home match of October 2018 was played behind closed doors. Leaving it out changes nothing in the score.

## Is skip safe?

- **Neighbours:** other ways to scale UEFA money, the entry fee spread over the group matches, takings per match from the last 1, 2 or 8 quarters, half-years left out of the averages, other prize lists, without 2016, without July to September 2018, without the one-off quarters and the year after. All skip.
- **Closest:** with the one-off quarters and the year after them left out, 17.1% against 15.5%, 8 of 15 won. Still a bigger miss.
- **Missing quarters:** if seven more were found and we won all seven with no miss at all, the word would still be skip.
- **Three half-years that were found only whole** (not part of the score): ours was nearer than the fixture step for July to December 2019, further off for 2014 and 2015. In 2014, when Lyon missed the group stage and the signal should have helped most, ours said 40.5, year ago 49.6, and 48.6 came.
- **Against "year ago" alone** ours wins 11 of 19 with an equal miss: still skip.

## Mistakes, corrected in results.md with a date

1. **April to June 2024 is not a first print.** The first total came on 25 July 2024: 368.3 less 104.7 from player sales, so 263.6 for the year. The study uses 264.1, printed in November 2024. The quarter would be 108.3, not 108.8. No word changes.
2. **"Requests were at least ten seconds apart"** holds per site. Between the language editions of Wikipedia and the archive four gaps were shorter (0 to 9 seconds).
3. **"About half the figures are comparatives"**: it is 16 of 39.
4. **Company goals.** The notice of 13 May 2024, which the study had opened, said the league's last EUR 50 million could come in by June 2024. So a large part of that quarter was announced before the forecast date. It pins only a part, and it would help both sides alike; the view without one-offs already deals with it.

Not corrected, no effect on any word: for the second measure the scorer's "average of the two hardest" can contain itself, and "year ago" is counted twice because the company goal equals it. A few side views differ from mine by up to 0.6 points for that reason.

## The offer and the listing

results.md agrees with the July 2026 notice: Euronext Paris segment B, 87.78% bought on 26 June 2026, a mandatory offer to be filed at EUR 0.1713 a share, subject to the regulator. It rightly says that the outcome is unverified. The page reads plainly.

## Doubts left

- The stand-in prize list for 2013/14 is probably too high. A list half as large makes our result slightly worse.
- Nine of the 19 quarters are from before 2020, and ten come after the brand licence, the league money and the sales of 2024. Those events, not matches, drive the largest misses.

## Access

No web requests. Two Quartr calls, each alone. No personal details or private paths were found in the tracked files.
