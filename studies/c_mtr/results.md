# MTR: half-year Hong Kong rail revenue from its own passenger counts (26 December 2026)

**Verdict: build with caution, only just, and we would not build it as it stands.** The miss was 1.50% against 1.88%, 12 of 20 won. Without January to June 2019 the lead is 8.7%, under the 10% bar. Independently reviewed: see `review.md`.

Most of the value is in MTR's *total* passenger count; splitting it by service adds little. The protocol asks for a rival that knows a new line has opened: last year's figure plus the addition. It misses by 5.66%. Harder ones, built after the score, cut our lead to between 7.0% and 10.7%, so a cautious reader could say skip. The tester first wrote "skip" for that reason; the reviewer pointed out that a rival shaped after the score cannot decide.

**Question.** MTR (0066 Hong Kong) posts monthly passengers for five services. Do passengers x last known revenue per passenger x the announced fare change give half-year revenue of Hong Kong Transport Operations (HK$11,850m in January to June 2026, about 45% of the group) before the results?

| Half-years | Our miss | Hardest frozen rival: last half x total passengers | Won | Same rival, knowing the new line | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023 (20)** | **1.50%** | **1.88%** | **12 of 20** | **1.66%** | **12 of 20** |
| Last 8 | 1.72% | 2.66% | 6 of 8 | 2.13% | 6 of 8 |
| 2012 to 2019 (15) | 1.46% | 1.84% | 9 of 15 | | |
| 2024 on (5) | 1.60% | 1.97% | 3 of 5 | same | same |
| Without January to June 2019 | 1.46% | 1.60% | 11 of 19 | same | same |
| Without January to June 2026 (seen beforehand) | 1.53% | 1.96% | 12 of 19 | | |
| 2020 to 2023 (8, not counted) | 13.3% | 7.3% | 2 of 8 | | |

With the last month always missing the lead is 17%; with the last two, 7.5%.

The second-hardest rival adds the fare change (1.89%). We beat it in only 10 of 20. Year ago x total passengers x fare was closer than ours in 11 of 20. **Since 2024 it has been better than our formula: 1.45% against 1.60%.**

## What does work

The passenger counts themselves. Rivals without them are far worse:

| Rival | Its miss | We won |
|---|---|---|
| Year ago x fare change | 3.87% | 13 of 20 |
| Year ago x latest growth | 4.44% | 15 of 20 |
| Last half | 4.89% | 16 of 20 |
| Year ago | 5.89% | 19 of 20 |

## Method

Fixed in `frozen_choices.json` and committed before any results document was downloaded (`requests_log.csv` has the times). Nothing is fitted.

For each service: passengers x last half's revenue per passenger x change in average fare level. Other income stays at last half's level. Three side versions, which cannot decide the verdict:

| Version | Miss | Won against the frozen rival |
|---|---|---|
| S1: a year ago as the base (the original idea) | 1.41% | 13 of 20 |
| S2: average of the two | 1.19% | 13 of 20 |
| S3: all six months | 1.48% | 11 of 20 |

S2 looks best, but picking it now would be hindsight. It could be re-scored on new halves.

## Doubts

1. **One half carries the lead.** High Speed Rail opened in September 2018. January to June 2019 was its first full half, and the frozen rival could not see it. Without that half our lead is 9%.
2. **A seasonal lean.** We are usually too low for January to June (8 of 11) and too high for July to December (9 of 9). Revenue per passenger depends on the season, so last half was not the best base.
3. **High Speed Rail is not a plain fare.** It earned HK$620m to 720m a half in 2020 to 2022 with no passengers. Our miss on that service is 7.3%, against about 2% on the others.
4. **Noise.** With 1% random error, we win half or more in only 60% of trials.

## Timing

Forecast dates: 31 July and 20 February. Results followed 8 to 26 days later (middle 14.5), between 16:17 and 16:33 Hong Kong time.

- **June is not always out in time.** Dated Internet Archive copies show June posted by 22 July (2015), 21 July (2018) and 31 July (2024). In 2019 it was still missing on 23 July and was up by 7 August (UTC), hours before the results of 8 August.
- **Missing months.** If no copy showed the last month by the forecast date, we used five months and filled the sixth at the growth so far. This cost almost nothing (1.50% against 1.48%).
- **Proof.** A dated copy backs the choice for 12 of 20 halves (`timing.csv`; some of these rest on an older copy). The other 8 (all of 2012 to 2014, January to June 2016 and 2026) rest on the usual timetable. On the 12 alone: 1.61% against 2.36%, won 8.
- **One revision seen:** High Speed Rail, January 2020, about 2%, not in a counted half. Otherwise the counts on 74 dated copies match today's file.

## Figure

First-printed values, in `printed.csv` with links. July to December is the full year less January to June. July to December 2018 is not counted (no earlier High Speed Rail revenue). For 2010 and 2011, other rail income is split evenly between halves (`frozen_amendment.json`). Fare rebates are not modelled. The 2018 fare date was corrected from 3 to 30 June before the first score; with 3 June the miss is 1.48%. No company guidance for this line was found; three profit warnings give none.

## Sources

- [MTR patronage page](https://www.mtr.com.hk/en/corporate/investor/patronage.php), using its own Export button. [Terms](https://www.mtr.com.hk/en/customer/main/terms_of_use.html): "You agree to use this Website for your personal, non-commercial use only". The owner ruled this is private use. The terms do not mention scripts, but they bar republishing and derivative works, so the table and forecasts stay local. Users may not "create derivative works of, or in any way exploit, any of the Content". **The owner should confirm they are content with this.**
- [HKEXnews](https://www.hkexnews.hk/): owner-reported permission (21 December 2026), not seen by us.
- Fare changes: papers of The Legislative Council, [www.legco.gov.hk](https://www.legco.gov.hk) (personal use allowed), and MTR's announcements. The exact days in June 2013 and 2014 are unverified (effect about 0.1%).
- [Internet Archive](https://web.archive.org): dates only; its terms were not read.

**Seen beforehand:** January to June 2026 revenue and its growth; rough totals for 2011 and 2012.

**Slips:** the patronage page was opened just before the terms page was found (no history was taken until the terms were read). The first Legislative Council papers were fetched in the same run as its terms. The Internet Archive was asked 76 times without reading its robots file or terms, and no robots check of HKEXnews was logged. The first score was committed together with the later checks, not before them; its hash is in `inputs_sha256.txt`.

## Next

Results for July to December 2026 are due about March 2027. The live forecast stays local, because MTR's passenger total could be worked back from it.

Forecasts of a reported figure, not investment advice.
