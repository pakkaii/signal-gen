# NVR: quarterly homebuilding revenue from its backlog and rivals' building speed (26 December 2026)

**Verdict: skip.** 19 counted quarters; the main forecast won 9 and missed by 7.3% on average, against 7.1% for "year ago x latest growth". Last 8: 4 won, 8.4% against 8.3%. **The outside signals earn no credit either:** backlog alone misses by 7.0%, less than backlog plus outside signals.

**Question.** NVR builds only after a customer has signed, so its order backlog is next quarter's revenue in waiting. It gives no forecast. Do the backlog, KB Home's results and the US Census housing data tell its next revenue about four weeks early?

**Short answer: they tell the price of a home, not how many are handed over.** The backlog gives the price to within 1.0%. The number of homes is missed by 7.2%, because the share of the backlog delivered in a quarter moves between 46% and 62%, and neither outside signal followed those moves well enough.

*What the figure means: homebuilding revenue is what NVR was paid for homes handed over in the quarter; it leaves out mortgage fees.*

| Quarters | Main (backlog + outside) | Hardest simple forecast (year ago x latest growth) | Won |
|---|---|---|---|
| **Counted (19)** | **7.33%** | **7.09%** | **9 of 19** |
| Last 8 counted (Q4 2024 to Q3 2026) | 8.39% | 8.34% | 4 of 8 |
| 2015 to 2019 (8) | 7.98% | 5.35% | 2 of 8 |
| 2024 on (11) | 6.85% | 8.35% (hardest here: average of two years, 7.45%) | 7 of 11 |
| 2020 to 2023, not counted (16) | 10.24% | 10.07% | 6 of 16 |

No counted figure of the main test was seen before the rules were fixed, so there is no separate "without seen" line for it.

*Correction, 26 December 2026 (review): in the line "2024 on", 7 of 11 is against year ago x latest growth; against the average of two years, the hardest there, it is 6 of 11. That no counted figure was seen early is our statement and cannot be proved: the table of figures was saved two and a half minutes after the rules were committed.*

**Do the outside signals add anything to NVR's own backlog?**

| Quarters | 1. Backlog only | 2. Backlog + outside | 2 closer in |
|---|---|---|---|
| **Counted (19)** | **7.04%** | **7.33%** | 12 of 19 |
| Last 8 | 8.62% | 8.39% | 6 of 8 |
| 2020 to 2023 | 10.76% | 10.24% | 10 of 16 |

- **The rule asked for two things:** a smaller average miss and more than half won. Only the second holds. The gains are small; one large loss, the first quarter of 2015 (8.8% against 3.2%), outweighs them. That quarter used the set starting weight of 0.5. Without it the two are level, at 7.25% each. Either way, nothing worth having.
- **Forecast 1 on its own is a skip as well:** 9 of 19 won, 7.04% against 7.09%.

**Other simple forecasts on the counted quarters:** average of the last four 8.1% (we won 10), same quarter a year ago 9.0% (11), average of the same quarter one and two years ago 10.3% (11), last quarter 15.1% (11), last quarter plus the last change 23.0% (14). Guidance: we found none in the pages we opened; not every page was read.

**Direction (information only):** against last quarter right in 12 of 19, against a year ago 14 of 19.

Forecasts of a reported figure, not investment advice.

## The method

**Forecast 1, NVR's own report only.** Homes = backlog in homes at the start x share delivered in the same quarter a year ago. Price = average backlog price x last quarter's ratio of price received to backlog price. Where the backlog price was missing, the ratio of a year ago.

**Forecast 2, the main one.** The homes of forecast 1, moved by building speed against a year earlier. Speed is the average of two readings:

- **Census:** one-family houses completed in the first two months of the quarter, divided by houses under construction at its start, US less West, as first printed.
- **KB Home:** revenue divided by homes under construction, for its quarter ending one month before NVR's.

The weight of the signal comes from earlier quarters only. It started at the set 0.5 and then stayed between 0.04 and 0.20 in the counted quarters: the data themselves said the signal is weak.

**Versions tried: five beside the main one, all fixed beforehand. A sixth was made after the score.**

| Version | Miss | Won against the hardest simple forecast |
|---|---|---|
| **Main** | 7.33% | 9 of 19 |
| Backlog only | 7.04% | 9 of 19 |
| A: backlog only, with NVR's own latest change in the share delivered carried on | 5.72% | 9 of 19 |
| B1: backlog only, last quarter's price, 31 quarters | 5.76% against 5.48% | 14 of 31 |
| B2: backlog + outside, last quarter's price, 31 quarters | 6.13% against 5.48% | 14 of 31 |
| C: main with the weight held at 0.5 | 7.26% | 9 of 19 |
| A2, after the score: A with last quarter's price, 31 quarters | 4.47% against 5.48% | 16 of 31 |

- **Version A** has a clearly smaller miss but wins under half, and loses 2015 to 2019 (6.3% against 5.4%). Take away one quarter, Q1 2024, and more than half of the gain goes.
- **A2** shows the same for the 12 quarters that had no backlog price: 3.20% against 2.93%, 5 of 12 won. So it is no lead either.

**Order:** rules and scorer first (42bafe4), then the figures (61528da), then one run, unchanged (`out_first.txt`, 6165d5e). No amendment. Later looks are in `checks.py` and `out_checks.txt`.

## What we learned

**1. The number of homes is the whole problem.** Share of the opening backlog handed over:

| | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| 2018 | 46% | 47% | 47% | 53% |
| 2019 | 54% | 52% | 54% | 58% |
| 2022 | 41% | 43% | 48% | 53% |
| 2024 | 50% | 51% | 51% | 55% |
| 2025 | 52% | 54% | 56% | 62% |
| 2026 | 48% | 50% | 48% | |

**2. The Census reading follows it a little** (correlation 0.37 over 51 quarters, 0.26 outside 2020 to 2023). **KB Home's does not** (0.0). Census alone was not a version fixed beforehand, so this is only a remark.

**3. A possible lead: the price of a home.** The queue named the average settlement price as a second figure. We did not fix a score for it beforehand, so this is information, not a verdict. The price part of forecast 1 was itself fixed beforehand.

| Revenue per home settled | Miss, counted 19 | Won | Last 8 | Miss, 2020 to 2023 |
|---|---|---|---|---|
| **Backlog price x last ratio** | **0.98%** | | **1.15%** | **0.80%** |
| Average of the last four (hardest) | 1.38% | 14 of 19 | 1.49%, 5 won | 3.77% |
| Last quarter | 1.41% | 15 of 19 | 1.64%, 7 won | 1.70% |

It stands exactly on the bar: one flipped win and it falls below it (see the correction below). It uses NVR's own last report and nothing from outside, so it says little that a careful reader of that report does not know. It would need a fresh test, best on other builders that print backlog prices.

*Correction, 26 December 2026 (review): this does not clear the bar. A plain average of the last two quarters misses by 1.24%, and the backlog price beats it in only 12 of 19 quarters and 4 of the last 8. The comparison was chosen after the score, so it is an observation about NVR's own report, not a signal or a lead.*

## Doubts

1. **Twelve quarters are missing.** Backlog prices at the ends of March, June and September 2014 to 2018 stand only in releases we may not fetch. The main count is therefore the first quarters of 2015 to 2018, all of 2019, and 2024 on. Side version B covers all 31 quarters and says the same: skip (14 of 31, 6.1% against 5.5%). On the 12 alone: 5 won, 3.7% against 2.9%.
2. **Few quarters, uneven years.** The main forecast did better than the simple one in 2024 to 2026 and worse before 2020.
3. **The Census area is far wider than NVR's.** US less West is the closest cut the release prints.
4. **Census files were loaded again later.** The site's own time stamps are often months or years after the release, though each file carries its original release date. We could not check that nothing inside was changed. *Added 26 December 2026 (review): the dates stored inside all 59 files are on or before the release day.*
5. **2019 backlog prices** for March, June and September come from the year-ago column of the 2020 releases, not from first prints. So do the figures for Q4 2020 to Q3 2021 and Q4 2022 to Q3 2023. They are not counted, but they feed later ones.
6. **Lennar was left out:** its homes under construction are not in the open SEC data, and purchases distort its growth.

**One unusual quarter.** In the first quarter of 2026 revenue fell 22% on a year earlier. We missed by 10.3%, year ago x latest growth by 21.4%. Without it: 7.2% against 6.3%, 8 of 18. No single quarter changes the verdict: the best one to leave out for us, Q3 2026, puts us 0.5 points ahead, about 6.5%, short of the 10% needed for caution, with 9 of 18 won.

## Timing

The forecast is dated by the later of the Census release, KB Home's results and NVR's report before. **Average lead 27 days, middle 28, shortest 15.** Census dates are printed in the releases; the results dates are those of the 8-K filings in the SEC list.

*Correction, 26 December 2026 (review): KB Home's revenue is dated by its results notice, but the value was taken from the quarterly or annual report filed later, and the notices were not opened. Counted from those reports, the lead is 12 days on average and 4 at the shortest.*

| Quarter | Last signal in print | NVR's results | Days |
|---|---|---|---|
| Q1 2015 | 20 Mar 2015 | 21 Apr 2015 | 32 |
| Q1 2016 | 23 Mar 2016 | 21 Apr 2016 | 29 |
| Q1 2017 | 23 Mar 2017 | 20 Apr 2017 | 28 |
| Q1 2018 | 22 Mar 2018 | 19 Apr 2018 | 28 |
| Q1 2019 | 26 Mar 2019 | 22 Apr 2019 | 27 |
| Q2 2019 | 26 Jun 2019 | 19 Jul 2019 | 23 |
| Q3 2019 | 25 Sep 2019 | 18 Oct 2019 | 23 |
| Q4 2019 | 9 Jan 2020 | 28 Jan 2020 | 19 |
| Q1 2024 | 20 Mar 2024 | 23 Apr 2024 | 34 |
| Q2 2024 | 20 Jun 2024 | 23 Jul 2024 | 33 |
| Q3 2024 | 24 Sep 2024 | 22 Oct 2024 | 28 |
| Q4 2024 | 13 Jan 2025 | 28 Jan 2025 | 15 |
| Q1 2025 | 24 Mar 2025 | 22 Apr 2025 | 29 |
| Q2 2025 | 23 Jun 2025 | 23 Jul 2025 | 30 |
| Q3 2025 | 24 Sep 2025 | 22 Oct 2025 | 28 |
| Q4 2025 | 9 Jan 2026 | 28 Jan 2026 | 19 |
| Q1 2026 | 24 Mar 2026 | 22 Apr 2026 | 29 |
| Q2 2026 | 23 Jun 2026 | 23 Jul 2026 | 30 |
| Q3 2026 | 22 Sep 2026 | 22 Oct 2026 | 30 |

Forecast 1 needs only NVR's last report, so it is ready about three months ahead.

## Next

**No live forecast to act on: the verdict is skip.** For the record, the fourth quarter of 2026, results expected in late January 2027 (our guess from past years):

- **Backlog only: $2,786m** (6,259 homes at $445,100). It assumes last year's record 62% of the backlog is delivered again. In the last three quarters deliveries ran below a year earlier, so this is probably too high.
- **Year ago x latest growth: $2,418m.** Version A: $2,383m.
- **Main forecast: not possible yet.** KB Home's quarter to November is not in the SEC data. With the Census part alone it would be about $2,730m.

## Sources and terms

- **NVR's figures:** quarterly tables of the annual reports 2014 to 2019 and results releases 2020 to 2026, read on Quartr; one link for each row in `nvr.csv`. Latest: [third quarter of 2026](https://web.quartr.com/m/documents/3955042). Checks: homes roll forward exactly from the third quarter of 2023 on, quarters add up to the printed years 2023 to 2025, and what remains against consolidated revenue in the SEC data is only the mortgage fees, in every quarter that could be compared.
- **Census:** US Census Bureau and Department of Housing and Urban Development, New Residential Construction, 59 releases, www.census.gov. Public data; robots file and terms allow it.
- **KB Home, and results dates:** data.sec.gov, first filed values.
- **Refused or barred, not used:** PR Newswire (terms ban automatic devices), NVR's investor site nvri.gcs-web.com (403), www.kbhome.com and www.lennar.com (403), and documents on www.sec.gov. **Permission from NVR or PR Newswire would give the 12 missing quarters of backlog prices.** Since version B already says skip on those quarters, it is not worth asking for this test alone.
- **Seen before the rules were fixed:** all of 2013 and 2014 and the first quarters of 2021 and 2022, none of them counted; and the third quarter of 2016, printed by a web search, which counts only in version B (without it: 13 of 30, 6.3% against 5.6%). Rivals' and Census figures were tabulated before the freeze, but not set against NVR's.
- **Rule slips:** (1) that web search. (2) The front pages of KB Home's and Lennar's investor sites were opened, after the robots check, to find their terms; the terms could not be read, and nothing was taken. (3) A stopped download of ours left a lock file in the shared download folder, which held up another study for about three minutes; we removed our own file once no process was using it.

**Commit names quoted here may have changed on 26 December 2026:** see [the list](../COMMIT_NAMES_2026-12-26.md).
