# Beijing Energy International: half-year revenue, from the electricity it reports generating

Tested and independently reviewed on 28 December 2026: the review agrees with skip (`review.md`).

**Corrections, 28 December 2026, after review:** the papers do print the electricity of the owned plants for 2014 and 2015 (see "Not checked"); Kong Sun could have 11 counted half-years, not 10; and the skip rests on capacity, now said below. No score or verdict changed.

## Verdict: skip

**Why, in two sentences.** Three to twelve weeks before its results, the company publishes how much electricity its plants made in each province, and we multiplied that by the latest price in each province. We missed revenue by 12.5% on average, while an easy guess using only the size of its plants missed by 6.1%.

**Most of the method is plain arithmetic.** Revenue is electricity times price, and the company prints the electricity itself. The only thing we guess is the price, and the price is what we got wrong.

| Miss as a share of the half-year itself | Won | Our average miss | Hardest simple forecast's miss |
|---|---|---|---|
| **16 counted half-years** (outside 2020 to 2023) | **7 of 16** | **12.5%** | **6.1%** |
| Last 8 of them | 4 of 8 | 6.2% | 5.7% |
| All 24, with 2020 to 2023 | 12 of 24 | 10.9% | 6.6% |

The project measures every miss in two ways and keeps the lower verdict. Here both say skip:

| Miss as a share of the average half-year | Won | Our average miss | Hardest simple forecast's miss |
|---|---|---|---|
| 16 counted half-years | 8 of 16 | 9.0% | 4.8% |
| Last 8 of them | 3 of 8 | 13.9% | 5.4% |
| All 24, with 2020 to 2023 | 13 of 24 | 8.9% | 7.0% |

A pass needs 70% won, 5 of the last 8 and a smaller miss than the hardest simple forecast.

**What one odd half-year does.** Our worst miss, July to December 2014, was more than 100% too high. Without it our miss falls to 6.5%, against 6.1% for the rival, and we win 7 of 15: still skip. Leaving out any other single half-year, or flipping one win, also gives skip.

**Second grade (B), our way of using the electricity: skip.** Total electricity times the company's average price of the last half-year missed by 6.8%, against our 12.5%. Splitting by province did not help. This grade does not change the verdict. None of the simpler ways of using the electricity beat the hardest simple forecast's miss either.

## The words

- **Beijing Energy International:** listed in Hong Kong (0686), earlier called United Photovoltaics and Panda Green. It owns solar and wind plants, mostly in China.
- **Revenue:** sales of electricity plus the "tariff adjustment", the state's top-up on the price. The top-up is booked when the electricity is sold, not when the cash arrives.
- **Half-year:** January to June comes from the interim paper. July to December is the year less the first half.
- **Capacity:** the size of the plants in megawatts, whatever they actually produce.
- **Hardest simple forecast:** the best of a list of easy guesses fixed beforehand that do not use the electricity made. In the first table it is last half-year's revenue times the growth in capacity. In the second it is revenue a year ago, times the growth in capacity, times the latest yearly change in the average price.
- **Counted:** 2020 to 2023 were unusual years and are shown but not counted. That leaves July 2014 to December 2019 (11) and January 2024 to June 2026 (5).

## The formula

For each province: electricity made by the company's subsidiaries in the half-year × the average price in that province in the newest results paper. Add up the provinces. A province that is new gets the paper's average price. Nothing is fitted.

The notice came 29 to 84 days before the results, 58.5 in the middle. In five counted half-years a profit alert also said something about revenue before the results, always after the notice, so the real lead was shorter there. For July to December 2018 an alert came out on the day of the notice itself. Each simple forecast was also scored with that alert's number put in, and the hardest one did not change.

## Why it fails

- **The price keeps falling.** Revenue per unit of electricity was 8% to 18% lower than a year earlier in each of the five half-years since 2024. We always use the last known price, so all five forecasts were too high, by 9.5% on average. The company's own alerts name lower prices, more trading at market prices and more electricity it was not allowed to deliver.
- **New plants.** The electricity made grew by more than 25% in several half-years. New plants can earn a different price from old ones in the same province.
- **The easy guess is good.** Capacity explains most of the growth. The electricity adds the weather, which matters less here than the price.
- **The 2014 miss is partly our own fault.** The 2014 notices counted plants before the company owned them, so we had to split them by size and days owned. For Qinghai, bought in June 2014, this gave a price nearly three times the later one, which cannot be right. We saw this only after the score and changed nothing.

One point in the idea's favour: the hardest simple forecasts take the newest capacity from the same notice as the electricity. Against guesses that use only the capacity known at the opening quarter, the result is still skip on both measures (10 of 16 won, a pass needs 12).

**The skip rests on capacity (added after review).** Against guesses that ignore plant size altogether, the electricity would have passed (13 of 16; 12.5% against 14.7%). But plant size is also printed in the ordinary results papers, months earlier, and guesses that use only that still give skip.

## Kong Sun, the second company: too few

Kong Sun (0295) gives no revenue by province, so the formula is total electricity × the newest average price. It has 10 counted half-years, and 12 is the minimum. (Corrected after review: January to June 2017 could be added, which makes 11. Our forecast for it would have been 17% too low.)

| Kong Sun, miss as a share of | Won | Our average miss | Hardest simple forecast's miss |
|---|---|---|---|
| the half-year itself | 7 of 10 | 4.7% | 7.3% |
| the average half-year | 8 of 10 | 3.1% | 8.0% |

This is better than the main company, but it is a side result: the rule set beforehand says it cannot raise the verdict. Its simple forecasts do not include capacity growth, the kind that beat us above. Revenue has also shrunk as plants were sold, and it is a small company now. The combined table in `out_first.txt` has the same gap, so its better grades should not be read as a pass.

## Next live forecast

None, because the verdict is skip. The next notice (July to December 2026) should come in late January 2027 and the results in late March 2027.

## What was fixed, and when

| Commit | Time (UTC, 28 December 2026) | What |
|---|---|---|
| f769a8d | 04:14:22 | Rules and scorer, before any revenue was read |
| ef52d2e | 04:20:28 | Beijing Energy's inputs, as fingerprints |
| c4de88b | 04:26:12 | Kong Sun's inputs, as fingerprints |
| c232ab1 | 04:27:33 | First score, unchanged |

One main version and three side versions were fixed beforehand. The scorer was run once. It was changed once after the rules were fixed and before any score, to add the 2018 alert to the simple forecasts (`frozen_amendment.json`). The change could only make the test harder, and the score is the same without it.

`recheck.py` works out our forecast from July 2016 on, and the hardest simple forecast of the first table from July 2017 on, without using the scorer. The misses agree, with two small differences we expected: July to December 2016 (0.7% too low instead of 1.7%), because the recheck leaves the part-owned plants in, and the simple forecast for January to June 2019 (0.7% too low instead of 0.3%), because it leaves the sold British plants in. The same tester wrote both.

## Sources and terms

- Results papers, output notices and profit alerts of both companies: hkexnews.hk, by script, at least 10 seconds apart. Permission reported by the owner, 21 December 2026; not seen by us. The tables of electricity, prices and revenue stay on this computer. Only scores, percentages and fingerprints are published.
- Exchange rates for the 2013 and 2014 papers, which are in Hong Kong dollars: European Central Bank reference rates.

## Not checked

- The electricity before mid-2016, where the split between owned and part-owned plants is our own estimate, was not rebuilt separately. For 2016 it can be compared with the electricity printed in the papers, and the total is within 1%. Corrected after review: for 2014 and 2015 the papers do print it, and our estimate was 25% too low for the first half of 2014. With the printed figures our miss is 8.6% instead of 12.5%, still skip.
- The company's "business update" of 17 November 2024 was searched for revenue words only, not read in full. Kong Sun's 23 alerts were listed, not opened.
- Whether analysts' forecasts would be harder to beat, and any link with share prices.

## Rules broken

None that we know of. Two things to know: the documents were read with every digit hidden until the rules were fixed, but words such as "the average price fell" were seen, and are listed in `frozen_choices.json`. The waiting code in `net.py` was changed during the download so that two testers share the site fairly; the 10 seconds stayed.

Forecasts of a reported figure, not investment advice.
