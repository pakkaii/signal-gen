# Alm. Brand: weather claims from Danish gusts and rain

**Final word: build with caution.** *Tested and independently reviewed on 28 December 2026.*

The reviewer rebuilt the index and all forecasts with separate code: same counts, same misses. Of 36 simple forecasts on the review list (30 of them new; list written before scoring), the hardest leaves 12 of 19 won, last 8: 4, miss 0.61 against 0.80 points; as a share of the own figure 11 of 16, last 8: 5, 26% against 34%. Both give caution. See `review.md`.

**Corrections, 28 December 2026 (review):**

- One more win would *not* have meant a pass. By the rules fixed beforehand, 14 of 19 falls below 70% when one win is flipped, so it would have been held at caution.
- The rain file's day label is one day early: "30 September" is the rain of 1 October. So each quarter's rain runs from its 2nd day to the 1st day of the next quarter. Still before the forecast date; with true days the score is the same (13 of 19, 0.61).
- The company did once print a storm cost early: 50 to 75 million kroner for the January 2022 storm, on 10 February 2022 ([report of that day](https://web.quartr.com/m/sources/s69957490519)). 2022 is not counted. None was found for a counted quarter.
- Rain values for all of 2018 and 2019 and for April to September 2026 were also recalculated later (April and November 2026), not only those of 2016.
- The gain is small lately: 2024 and 2025 alone give 5 of 8, 0.67 against 0.69.

## Verdict

**Build with caution.** Danish gusts and rain forecast this insurer's weather claims better than every simple rule named beforehand. The average miss was 0.61 percentage points against 0.86, 28% smaller. It was closer in 13 of 19 quarters (68%). The bar for "worth building" is 70%, so it fell short (one more win would still have been held at caution, see the corrections). The last 8 quarters give 5 wins, but there the miss is only 7% smaller (0.62 against 0.67).

## What was tested

Alm. Brand is a Danish insurer. Each quarter it prints its **weather-related claims as a percentage of premiums**: what storms, cloudbursts and snow cost it, after its own insurers (reinsurers) have paid their part. The figure averages 2.2% in the quarters counted here and moved between 0.5% and 4.2%.

The formula, fixed before any weather or claims were read:

1. **Storm index:** for each day and each of Denmark's 98 municipalities, take the strongest 3-second gust above 24.5 metres a second, times a weight for people living there. Add up the quarter.
2. **Rain index:** the same with the heaviest 30 minutes of rain above 10 millimetres.
3. **Forecast:** average claims of the last 8 quarters, plus a slope times (storm index less its average over those 8), plus a slope times the same for rain. The slopes come only from earlier quarters.

The forecast is dated the 3rd day after the quarter ends. The company reported 13 to 47 days after that date (2019 and since 2024; the dates of 2018 are unverified).

**Counted:** 19 quarters: all of 2018 and 2019, and January 2024 to September 2026. 2016 and 2017 are needed to learn the slopes. 2020 to 2023 serve for learning only.

## Result

| Counted quarters | Ours | Hardest simple forecast | Won | Last 8 |
|---|---|---|---|---|
| Miss in points | **0.61** | 0.86 | 13 of 19 | 5 of 8 |
| the same, as a share of the average level | 28% | 39% | | |
| Miss as a share of the quarter's own figure (16 quarters of at least 1.0%) | **26%** | 35% | 12 of 16 | 5 of 8 |

- By points: caution. By share of own figure: worth building. The lower one counts. Quarters under 1.0% were left out of the second measure, as fixed beforehand, because a share of a near-zero number says little.
- **Hardest simple forecast** on both measures: the average of the same quarter in all earlier years. 25 simple forecasts were ranked; one of them, an early company notice, was not found for any counted quarter and falls back to the last 8 quarters. Others in points: average of all quarters 0.93, last 8 quarters 1.01, half a year ago and half last quarter 1.03, a year ago 1.26, last quarter 1.46.
- **The company's own printed normal** missed by 1.56. It is too high (3 to 4% a year). Even with its split by season, printed only since October 2025, given to all years in hindsight, it misses by 1.59.
- **Not used as rivals, because they come after the forecast date:** the report of Tryg, a larger Danish insurer, and the analysts' forecasts that the company publishes about a week before results. Whether those contain this line was not checked. Anyone who waits for Tryg may do better than our simple rivals.

**Second grade (our extra steps):** a plain fitted line without "last 8 quarters" does as well (0.62; it won 14 of 19 against the simple forecast, but it was not the main formula, so this does not lift the verdict), and a steeper storm index does as well (0.64). Both weather terms are needed: storm alone misses by 0.82, rain alone by 0.82. So the weather does the work, not our refinements.

## Checks after the score (they do not change the verdict)

- Without the biggest storm quarter (January to March 2024): 12 of 18, miss 26% smaller. Leaving out any one quarter keeps the gain between 20% and 35%.
- 2018 and 2019 alone: 26% smaller. 2024 to 2026 alone: 16% smaller, 7 of 11. The rival is picked again for each group.
- **Summer is the weak spot.** In the five July to September quarters it won 2 or 3, depending on the rival, with a miss of 0.85. Cloudbursts hit one town and miss the next.
- It was on the right side of the average of the last 8 quarters in 16 of 19.
- If 2022 is read for Alm. Brand without Codan: 12 of 19, 26% smaller. With the later, restated figures for January 2023 to March 2024: 10 of 19, 24% smaller. The gain in the miss holds; the count of wins is fragile.

- Against the same rival as above, the 6 quarters with the fewest storms: 4 won, 0.67 against 0.83. The 6 with the most: 5 won, 0.58 against 0.99. (With the best rival picked afterwards for just those 6 stormy quarters, it won 2 of 6.)

## Data

- **Weather:** Danish Meteorological Institute (DMI), open climate data by municipality and day, 2011 to 27 December 2026. No key. Its terms: Creative Commons BY 4.0. Credit: DMI. The data host has no robots file (404, read by the scouts). 32 requests, all answered.
- **Weights:** Eurostat population of the 11 Danish provinces, 1 January 2015, shared equally among each province's municipalities. Denmark's own statistics service was not asked because it had failed on 26 December.
- **Claims and dates:** the company's decks and reports, read through Quartr, one link for each figure in `claims.csv`. For example [2.0% for July to September 2026](https://web.quartr.com/m/sources/s56357828505), [4.0% for July to September 2019](https://web.quartr.com/m/sources/s56555452331). 33 of the 43 have a second reading.
- **Buying Codan's Danish business in 2022** doubled the company. Percentages of premiums take care of size, not of a different mix. Codan sorted its claims differently in 2022.

## Doubts

1. **Was it public then?** Not shown for the old years. The gust file for 2016 was calculated in January 2018, the rain file for 2016 in April 2026, and both were loaded later. The measurements are of those days, but this product was not proven to be downloadable in 2016 to 2019. For 2024 to 2026 it is likely; the newest day was there the next morning.
2. **The figures for 2016 to 2018 are not first prints.** They come from year-ago columns of the 2019 decks, and two (October to December 2016 and 2017) are worked out from the year. Report dates of 2016 to 2018 are mostly unverified; this does not touch the forecast dates.
3. **Few storms.** The slopes rest on a handful of big quarters, most of them between 2020 and 2023.
4. 13 of 19 is not far from luck. One win more or fewer still gives caution (corrected 28 December 2026).
5. The company raised its yearly outlook on 5 October 2026, partly for low weather claims. Our date, 3 October, is before that. Such notices can shorten the lead.

## What was seen before the rules were fixed

I had read the scouts' notes. They give ranges (0.5% to 4.0% in 2016 to 2019, 0.9% to 4.7% since 2024), average levels, misses of several simple rules, and one quarter in kroner: 82 million for April to June 2026, mainly from one April storm. I had seen no quarterly percentage tied to its quarter. Without that quarter: 12 of 18, 26% smaller. The scouts who picked the idea had seen nearly all quarters, including the last 8, so a pass would have been held at caution anyway.

## Slips

- Two Quartr calls went out in one message, and four others shared a message with another command. No refusal came.
- Eurostat's terms were not opened again; I relied on an earlier study that read them (re-use allowed). Its robots file was read first.
- For April to December 2022 the group's figure was chosen over Alm. Brand alone while collecting, before the score. Both are shown.
- Labels in `checks.py` and two side checks were added after the inputs were known.

## Times (computer's clock, 28 December 2026)

Rules and scorer 15:37 (24afadc), inputs 15:49 (ce7f527), first score 16:00 (86a310e), checks 16:00. The weather download ran from 15:38 to 15:47; no index value was looked at before the score.

## Next forecast

October to December 2026: weather complete about 1 January 2027, forecast dated 3 January, **results on 28 January 2027** (25 days later). Tryg is expected on 22 January (search, unverified). From 2027 the first-quarter report comes on 15 April, which cuts the lead to 12 days. A live forecast should use the same formula, or the plain fitted line, which is simpler.

*Forecasts of a reported figure, not investment advice.*

## Live forecast: October to December 2026

*Set up on 28 December 2026. Nothing is saved yet.*

- **Forecast:** weather claims as a percentage of premiums, by the exact formula that was tested. `forecast_live.py` rebuilds the test first (`--check`: 16 values, 0 differ).
- **To beat:** 1.46%, the average of October to December in all earlier years without the dearest quarter ever. If the company prints the cost itself before we save, that number takes its place.
- **Also saved:** the plain fitted line, and the hardest forecast of the first score (2.09%).
- **Saving day:** 3 January 2027. **Results:** 28 January 2027 (found by a web search, unverified).
- **The last rain day needs care.** The rain label is one day early, so "31 December" is the rain of 1 January. The weather office's file also shows the running day, with only the hours so far. The script therefore counts a day only if it was worked out after the day had ended.
- **If a day is missing:** nothing is saved and it is tried again each evening until 8 January. Tryg, the larger insurer, is expected on 22 January (unverified); by our notes its earliest report comes about nine days after a quarter's end. On the 8th the rule of the test applies: missing days count for nothing if at least 90% of the days are there, and the saved row names them.
- **Doubts:** the last week or so will not yet have passed the weather office's own check. The gain in the test was small in 2024 and 2025. Whether the report of 28 October 2026 says anything about the cost of the October storm was not looked up.
