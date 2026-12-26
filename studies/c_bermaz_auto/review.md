# Independent review: Bermaz Auto, revenue from Malaysia's car register (26 December 2026)

The reviewer did not write the test. Everything was scored again with separate code (`review.py`, output in `out_review.txt`). "Miss" is the average miss in percent. Counts are for the 32 quarters outside 2020 to 2023 unless stated.

## Verdict: build with caution, close to worth building. I do not agree with "worth building".

Every number in the test is right and every bar is passed. But at least 3 of the last 8 quarters, and by the plain count 6, had been seen before the rules were fixed (section 1). Earlier tests with 3 seen were held at caution for that reason. There is no ground for an exception.

| | Won | Our miss | Rival's miss |
|---|---|---|---|
| Counted | 25 of 32 | 6.2% | 13.7% |
| Last 8 | 7 of 8 | 5.2% | 11.5% |
| 2015 to 2019 | 14 of 20 | 7.1% | 14.5% |
| 2024 to 2026 | 11 of 12 | 4.7% | 12.5% |

Two more warnings belong at the top:

1. **This open file did not exist for most of the test.** Its catalogue entry was first added on 25 May 2024. Of the 32 quarters, 22 ended before that. On the 10 that ended after it we won 9, 5.2% against 13.3%. Ten is too few to stand alone, so the pass leans on older quarters.
2. **A cleverer rival would also give caution.** Letting the forecast learn from past quarters how strongly revenue follows the whole car market gives a smaller miss than "same as last quarter": 12.4% to 13.0%. We beat it in only 21 or 22 of 32, and 23 are needed. I would not let it decide alone, for the reasons in section 2.

## 1. What had been seen before the rules

The rules were committed on 26 December at 14:57:34 UTC.

| Who, when | What | Of the last 8 |
|---|---|---|
| Scout, 18 December | revenue and car counts for July and October 2026, turned into revenue per car | 2 |
| Second scout checking the idea, 18 December | revenue set beside car counts for April, July and October 2026, and July and October 2019 | 3 |
| The same scout, as the base | revenue and car counts of the year-ago quarters: April, July and October 2025, and July and October 2018 | 3 more, **6 in all** |
| The same scout | opened the report that prints January 2026 and January 2025; neither is quoted in the note | the last 2 |
| Scouts of 23 and 24 December | revenue for July and October 2026, from the press | none new |
| Scout of 26 December | "Bermaz recent revenue" in search summaries, quarters not named | not known |
| This tester | percent changes for the five compared quarters; direction words for October 2025 and January 2026 | 3, plus 2 by direction |

- **The draft understated this.** It said "no revenue amount" was seen. That is true of the tester, not of the project. The frozen file does name the year-ago quarters.
- **Same words as before:** Genmab's rule was "with half of the last 8 seen, the best possible verdict today is 'build with caution, close to worth building'", and only if the unseen quarters also pass. Eneva and Adani Power were held there with 3 of 8 seen, Agenus with 4, Millat with 5.
- **The cap applies on any count:** 3 of 8 is the smallest, and it equals Eneva and Adani Power.
- **The unseen quarters pass,** so the verdict stays at caution and does not fall further.

| Left out | Unseen quarters won | Our miss | Rival's miss | Unseen in the last 8 |
|---|---|---|---|---|
| 5 compared | 22 of 27 | 5.4% | 14.4% | 5 of 5 |
| 10, with their year-ago quarters | 17 of 22 | 5.4% | 14.1% | 2 of 2 |
| 12, with the opened report | 15 of 20 | 5.8% | 14.2% | none left |

- **The case against the cap:** what was seen spoke against the idea. The second scout rejected it. But the tester knew that cars swing more than revenue when keeping a 75% share, so the choice was not blind.
- **What would lift it:** new quarters. As with Adani Power, it moves up if the next three hold (results about March, June and September 2027).

## 2. Rivals

Twenty-three plain combinations were tried, all without the make: last quarter, whole market at full or part strength, usual season, latest growth, averages, and the tax holidays. **None beats "same as last quarter" over the 32.** The closest without hindsight uses the market only in tax holiday quarters: 13.8%, and we won 24. "Last quarter x market growth" is harder only lately (7.2% on the last 8, and we won 6). Over all 32 it misses 17.5%.

Even with that switch made in hindsight (last quarter to 2023, market growth from 2024), the rival misses 13.1% and we win 24.

**Rivals that learn from earlier quarters:**

| Rival | Miss | We won | Verdict it would give |
|---|---|---|---|
| Season only | 13.6% to 13.9% | 23 to 25 | worth building |
| Market, with or without season or latest growth | 12.4% to 13.0% | 21 or 22 | **caution** |
| The same, but a growing market may not lower the forecast | 13.3% to 13.4% | 24 | worth building |

Why the middle row does not decide:
- Until 2020 it had learned that revenue **falls** when the car market grows (effect of -0.4 to -0.7). From late 2020 it learned the opposite (+0.3 to +0.5). Its extra wins before 2020 come from the backwards relation, which nobody would have trusted.
- The rules compare with simple forecasts. This one is fitted, and ours is not.
- It was found after the score, among more than 50 forms. Our miss is still half of its miss.

**The whole market, both ways.** Point 19 says the rival must not use the signal but gets every free step. The precedents do not settle this case: Tan Chong Motor had no market rival. I treat the market total as a free step, because the makers' association prints it and this company quotes it. That is the harder reading, and the frozen file chose it too.

| | Hardest simple rival | Verdict |
|---|---|---|
| Market total allowed | last quarter | worth building, before the cap |
| Market total not allowed | last quarter | worth building, before the cap |
| Allowed, and learned from the past | market and season | caution |

## 3. Brands

Kia, Peugeot and XPeng were sold by subsidiaries (65%, 55% and 85%), so they are in group revenue. Only the factories are associates. All dates come from company notes, and the rules were committed before revenue was tabled.

- **Mistake: the Peugeot start.** The study counts Peugeot from 1 February 2021 and says the seller became a subsidiary "early in 2021", citing the report of 10 March 2021. That report says 20%. The June 2021 report gives the date: **8 June 2021**. By the study's own rule, counting should start then. No counted quarter changes. In 2020 to 2023 our miss goes from 5.9% to 5.7%.
- **Peugeot's end** is unclear in the reports: 30 November 2023 in one, 28 February 2024 in the next. With the later date: 25 of 32, 6.2%.
- **Kia to January 2026** instead of 28 November 2025: 25 of 32, 6.2%.
- **No sign of hindsight in the dates used for counted quarters.** The ends of Peugeot, Kia and XPeng were announced before the forecast dates that use them.
- Mazda only: 24 of 32. Counting Kia and Peugeot also when others sold them: 21 of 32, caution. So the brand rule matters.

## 4. The count, and whether it was in print

Counted again from the raw files: no difference in any of 63 quarters, for our cars or the whole market.

The public change log of data.gov.my's catalogue ([GitHub](https://github.com/data-gov-my/datagovmy-meta)) shows:
- **First entry: 25 May 2024**, with cars from 2000 to April 2024. An earlier version elsewhere cannot be ruled out.
- **Each quarter since then:** the last month was posted 6 to 12 days after quarter end, and 27 to 36 days before results. Twice (April 2025, October 2026) it came on day 12, one day after the assumed date. That costs nothing here.

For 2015 to 2019 there is indirect support. The company quoted the makers' association at the time on growth in Mazda sales:

| 2018 against 2017 | Printed then | Today's register |
|---|---|---|
| January to April | +47% | +57% |
| January to July | +43% | +44% |
| January to October | +59% | +61% |
| Full year | +67% | +65% |

So counts by make existed then and mostly agree. That does not show that anyone could get them free, monthly and before day 11. The register total is 101% to 106% of the association's yearly totals for 2018 to 2026.

## 5. Figures

All 49 first versions on disk were read again, taking each quarter from the year to date where possible. All quarters and all report dates match. None of the 42 figures reprinted a year later had changed.

**The three missing reports would not change the verdict.** Moving any one of them by 5% either way leaves 25 or 26 wins. Without every quarter they touch: 20 of 25, 6.2% against 13.9%. April 2017 is also confirmed, rounded, by the report three months later. One loose end: the yearly total printed in 2018 for that year is 0.03% above the four quarters.

## 6. Fragility

- Without the five quarters seen by scouts: 22 of 27, 5.4% against 14.4%.
- Any one quarter removed: 24 or 25 of 31, always worth building.
- One or two wins flipped: still worth building. Three: caution. The words in this section are before the cap.
- **Two wins are ties in practice:** April 2024 (by 0.01 points) and April 2018 (by 0.09). Count both as losses and it is 23 of 32, exactly the bar.
- Share moved by cars from 50% to 100%: 23 to 27 wins, always a pass.
- The simpler form still beats ours (5.8% against 6.2%). The write-up says so.

## 7. Permission and private figures

- The permission is worded as asked: reported by the owner, 26 December 2026, not seen by us.
- No table of revenue is in git, now or in the folder's history. Only its hash is.
- **But the table can nearly be rebuilt.** `out_first.txt` prints, for each quarter, how far last quarter's revenue was from this quarter's. Chained together with any one published figure, that gives the whole series to about 0.1% a step. The file is committed and must not be altered here. **The owner should decide before the next push** whether the permission covers it. My output gives no figures by quarter beyond the size of five narrow wins.

## 8. Slips corrected in results.md

0. The verdict, and the account of what had been seen.
1. Peugeot start date and its reason.
2. "We cannot show when the open file first went online": now dated.
3. "The reports were downloaded before the rules were fixed": the last 12 requests, back to the oldest reports, came after the rules commit of 14:57:34. The frozen file makes the same claim and is left as it was.
4. "None beat 'same as last quarter'": true of the eight tried then, not of the learned ones here.
5. Posting on day 12 in two quarters, and the note on rebuilding the table.

**Remaining doubts:** free monthly counts by make before May 2024; whether later corrections changed old counts; whether the press gives this revenue earlier.
