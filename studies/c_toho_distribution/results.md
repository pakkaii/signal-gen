# Toho: do its monthly film takings forecast the revenue of its film distribution?

*Tested and independently reviewed on 28 December 2026. Final word: **build with caution**. The review is in `review.md`.*

## Verdict

**Build with caution.** Our forecast of Toho's quarterly distribution revenue missed by 12.5% on average. The hardest simple forecast missed by 19.6%. Ours was closer in 26 of 38 quarters (68%) and in 6 of the last 8. One more win would have reached the 70% line, but a pass that hangs on one win is held at caution anyway.

Measured against the size of an average quarter instead, the misses are 12.6% and 21.8%, with the same wins and the same word.

**Correction, 28 December 2026 (review): the lead is smaller than that.** Against a harder simple forecast added in the review, ours missed by 12.5% against 17.0% (12.6% against 19.0% on the other measure), won 23 of 38 and 5 of the last 8. The word stays the same. In 2013 to 2019 alone it would be skip (16 of 28, 12.6% against 13.7%). The harder forecast is half Toho's yearly outlook less what is done, split evenly, and half year ago times the growth in its cinema notice.

**The takings say almost everything about one part of the line and nothing about the other.** The cinema part (Toho's cut of ticket money) is forecast almost exactly. The rest (streaming, television, video, exports, co-production, foreign films) jumps for reasons the notices do not show, and causes nearly all of our miss.

**Second line, for information only: "distribution to cinemas in Japan".** There we missed by 2.1% against 24.9% and won 35 of 38, 7 of the last 8. The grading rule alone would call that "worth building", but it is not a pass. *(Correction, 28 December 2026, review: it is mostly Toho's own cut of the same takings. It is also too small at present, 12.5% of group revenue in the last four quarters.)* It does not change the verdict: we chose the whole line before scoring, because the cinema part is often under the project's bar of 15% of group revenue (11.9%, 10.9% and 15.3% in the years to February 2024, 2025 and 2026).

**Much of this is arithmetic.** Toho adds up the ticket sales of its films every month and publishes the total. Its cut is a fairly steady share. The use is that a very jumpy figure is roughly known a month early.

## What was tested

- **Company:** Toho (9602, Tokyo), Japan's largest film distributor. A distributor rents films to cinemas and keeps a share of the ticket money.
- **Figure:** revenue of film distribution (映画営業事業), 16% to 22% of group revenue by year *(added in the review: 15.3% in the last four quarters, just over the bar)*. Papers print running totals from 1 March, so later quarters are one total less the one before.
- **Signal:** Toho's monthly notice of takings of the films its own department distributes. It prints no revenue.
- **Formula:** takings of the three months without consumption tax, times the cinema part's share of takings over the last four reported quarters, plus the average of "the rest" over the same four quarters. Nothing is fitted.
- **Why two parts:** a hit doubles ticket money, but not television or streaming income. Both parts are printed.
- **Counted:** 38 quarters, December 2012-February 2013 to September-November 2019 (28) and March 2024 to August 2026 (10). Quarters with any month in 2020 to 2023 are left out.

**The regrouping of March 2025.** Toho moved film rights and anime work to a new segment. The papers of the following year print last year's figure on the new basis. We use it only once it was in print, and scale the quarters not yet regrouped by the share that stayed. For March-May 2025 nothing was in print yet. All simple forecasts get the same base.

## Results: whole distribution line

Average miss as a share of the quarter's own figure; in brackets, as a share of an average quarter.

| Forecast | All 38 | 2013-19 (28) | 2024-26 (10) | Last 8 | Our wins (38 / last 8) |
|---|---|---|---|---|---|
| **Our formula** | **12.5** (12.6) | 12.6 (12.3) | 12.2 (13.4) | 11.3 (11.3) | |
| **Hardest: half Toho's yearly outlook less what is done, half average of this quarter in three years** | **19.6** (21.8) | 15.8 (14.8) | 30.0 (41.5) | 27.4 (37.1) | 26 / 6 |
| Average of this quarter in the last three years | 20.5 (22.3) | 18.4 (16.6) | 26.4 (38.3) | 23.5 (33.9) | 24 / 4 |
| Year ago x growth in Toho's cinema notice | 22.4 (22.7) | 19.8 (17.4) | 29.7 (37.4) | 26.2 (30.7) | 25 / 5 |
| Yearly outlook less what is done | 22.9 (24.3) | 18.4 (16.7) | 35.5 (45.6) | 34.1 (42.3) | 25 / 7 |
| Same quarter a year ago | 25.9 (27.3) | 22.6 (20.4) | 35.2 (46.9) | 35.9 (46.8) | 24 / 7 |
| Last quarter | 36.8 (34.5) | 34.4 (29.8) | 43.5 (47.8) | 47.7 (49.7) | 28 / 6 |

All 103 simple forecasts are in `out_first.txt`. With the one-win rule, 64 of them give caution, 39 worth building and none skip.

**Second grade, against shorter forms of our own formula: skip.** Our steps do not earn much:

| Version using the notices | All 38 | Last 8 | Wins against the hardest |
|---|---|---|---|
| Our formula | 12.5 (12.6) | 11.3 | 26 / 6 |
| The same, tax ignored (hardest shorter form) | 12.5 (12.6) | 11.3 | 26 / 6 |
| Average of the two simplest forms (from last year, from last quarter) | 13.1 (14.1) | 11.0 | 25 / 7 |
| One share for the whole line (the idea scouts' formula) | 13.5 (14.4) | 12.9 | 27 / 7 |
| Year ago x growth of takings | 16.2 (17.9) | 14.7 | 22 / 7 |
| Our formula from two months only | 22.3 (23.1) | 19.1 | 15 / 5 |

- Against the "tax ignored" row most quarters are ties, because tax cancels out when it did not change. That is why the second grade is skip.
- The idea scouts' formula wins one quarter more than ours. It too would be held at caution, since one win flipped takes it below 70%.
- Three months are needed. Two are not enough.

## Results: distribution to cinemas in Japan (second line)

| | All 38 | 2013-19 | 2024-26 | Last 8 |
|---|---|---|---|---|
| Our formula | 2.1 (2.3) | 1.1 (1.0) | 5.0 (6.0) | 5.1 (6.0) |
| Hardest: average of this quarter in three years x ticket price | 24.9 (24.8) | 24.8 (21.1) | 25.3 (35.3) | 28.4 (40.1) |
| Won | 35 | 26 of 28 | 9 of 10 | 7 |

- All 38 forecasts were within 10%, 33 within 5%. The worst was 7.4%.
- It holds with one win flipped and with any quarter left out.
- It has become less exact: the printed line was redefined in 2022 and probably covers foreign films of Toho-Towa too, which our notice leaves out (our reading, unverified).
- For up to 9 quarters some simple forecasts lacked an old figure (none is printed from August 2022 to February 2023) and took last year's instead.

## How solid is the main result?

- **Where the miss comes from:** cinema part 1.9% of an average quarter, the rest 12.3%. The rest was 14% of the line in 2013-19 and 27% since 2024. It ranged from -7% to 49% in single quarters.
- **One win flipped:** caution.
- **Without any one quarter:** 27 to 29 times caution, 9 to 11 times just over the 70% line, by at most one win.
- **Without the regrouped year:** caution (23 of 34; 12.8% against 17.8%).
- **Without the biggest film (June to November 2025):** caution (24 of 36; 12.9% against 17.8%). On the other measure 22 of 36.
- **Without the quarters whose revenue was seen before:** caution (23 of 34; 11.9% against 18.4%).
- **2013 to 2019 alone:** caution, but only 18 of 28, 12.6% against 15.7%.
- **The wins come from the big moves.** In the 12 quarters that changed most on the year we won all 12 (9.6% against 32.2%). In the other 26 we won 14, and the average miss was no better.
- **Best mix of any two simple forecasts, picked with hindsight:** 17.0%; we won 23 and 5. Caution. *(The review counts this one as the hardest.)*
- **Size of misses:** 13 of 38 within 5%, 18 within 10%, worst 29.7%.

## Main doubts

1. **The rest is out of sight.** Its share has grown, and in single quarters it alone put our forecast wrong by 26% to 44% of an average quarter. Which sales caused this was not checked.
2. **A small step in the signal.** Since the notice of February 2026 the number covers Japanese films only; foreign films stand on a second page. Printed growth rates still fit last year's notices, so the break looks small. We did not correct for it.
3. **2022 changed the cinema part's definition** (before: parent company alone, before internal transfers). The base of every counted quarter lies on one side of the change.

## Timing

The third notice came out 28 to 37 days before the results, usually 34. Dates are from Toho's own news list (`timing.csv`). Only what was in print five days before the results is used. The notice for February 2018 could not be read by script; its value comes from a later table, and its date is that of the notice.

**Was a distribution notice corrected?** No. The correction of 17 November 2026 concerns only the cinemas' notice. All 1,308 monthly values repeated in later film notices agree with the first prints, including October 2026.

**Added in the review, 28 December 2026:** Toho did correct some results papers (October and November 2013, September 2015, October 2025). Those notices are not on disk. The next year's printed growth fits our totals for the line. The film notice for December 2012 came out on 16 January 2013; our file has 13 February, with no effect.

## Next quarter: September to November 2026, results 14 January 2027

No forecast is saved or shown here. The formula needs only what is on disk, all in print by the cut-off of 9 January:

- **Takings:** the notices for September 2025 to November 2026. The last came out on 9 December 2026.
- **Revenue:** the whole line and the cinema part for September 2025 to August 2026, from the papers of October 2025 to October 2026.
- **No regrouping step:** all four base quarters are on the new basis. Tax is 10% throughout.
- **For the hardest simple forecast** *(corrected in the review, 28 December 2026)*: Toho's yearly outlook for the line, printed in the slides of April, July and October 2026 and not changed, and Toho's cinema takings for September to November 2026, with October as corrected on 17 November 2026. The exact steps are in `review.md`.

**Watch:** the paper of October 2026 says income from a joint project with Netflix helped June to August, so the average of the rest may be too high. A Godzilla film opened in this quarter and also ran abroad; when its foreign income is booked is unverified.

## Sources and terms

- Everything came from Toho's papers, notices and slides already on disk. **No request was sent to any site, and Quartr was not used.**
- Toho's terms are ordinary copyright wording (see `../c_toho_cinema_revenue/results.md`). The owner ruled this is private use. Tables stay on this computer; only scores, dates and fingerprints are in git.
- **Unverified:** the ticket prices in a few simple forecasts, partly from memory. They do not enter our formula.

## Order of work, and slips

| Step | Local time | UTC | Commit |
|---|---|---|---|
| Rules and scorer | 14:32:10 | 06:32:10 | 78a0217 |
| Inputs, fingerprints | 14:42:54 | 06:42:54 | 9c470d3 |
| First score, unchanged | 14:53:26 | 06:53:26 | 560ec68 |
| Checks | 14:54:11 | 06:54:11 | fd34731 |

- **Partly seen before.** From the scouts' note we knew revenue for March 2024 to February 2025, how far simple forecasts miss (year ago 27.7%, outlook less what is done 21.3%), and the cinema study's side score for distribution and cinemas together (6.9% against 11.8%). No takings were seen before the rules.
- **Papers were opened before the rules with digits hidden,** but the words "up" and "down" and the length of numbers stayed visible.
- **The input tables were first built 24 seconds after the rules were committed,** though committed ten minutes later. In checking them the tester saw revenue in 18 papers and takings of several months before the score. Rules and scorer were not changed.
- **Checks by eye:** 18 papers, the 2011-2012 table, 6 notices and 4 outlook slides, all in agreement. By script, 60 printed growth rates of the whole line and 58 of the cinema part fit last year's prints.
- **Versions using the notices:** 10, all fixed beforehand. `extra.py` was written before the score, `extra2.py` after it.

Forecasts of a reported figure, not investment advice.

## Live forecast (September to November 2026, results on 14 January 2027)

- **What is forecast:** revenue of the whole film distribution line for the quarter, as first printed (nine months less the half-year).
- **Formula:** the tested one in two parts, unchanged. The plainer form with one share for the whole line is saved beside it.
- **Forecast to beat:** the hardest one of the review (half of what is left of the yearly outlook, half a year ago x growth of takings at Toho's cinemas, October as corrected). Beside it stand the hardest one of the first score and last year's figure. The outlook is the newest in print (15 October 2026).
- **The numbers** are in `live_forecasts.csv`, made by `forecast_live.py`, which refuses to save after 9 January 2027.
- **A real test:** our forecast lies far below every simple one shown, because Toho's films took much less than a year ago.
- **Doubts:** the rest of the line jumps for reasons the notices do not show. June to August held income from a joint project with Netflix, which lifts our average of the rest. A Godzilla film opened in this quarter and also ran abroad; when its foreign income is booked is unverified, and it could lift the result.
- **Not separate evidence:** the three Toho lines share the same company and hit films.
- **Saved on 28 December 2026.**
