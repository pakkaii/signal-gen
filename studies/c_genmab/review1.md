# Independent review: Genmab's DARZALEX royalty from J&J's sales

**Verdict: the result holds. Build with caution, close to worth building** (the highest the cap allows).

## Rebuild
My own code (`review1.py`) matches all 420 values in `periods.csv` and every headline count. The last royalty, guidance and exchange rates were all public by J&J's results day. The shortest lead is 14 days. I also recalculated all 47 quarterly exchange rates from the European Central Bank file: no differences.

## Errors
1. **Unfair guidance comparison.** In October-December the script averaged guidance over 6 quarters (9.24%) but the simple forecast over 5 (7.80%). On the same 5, guidance is better (6.96%), so guidance should be the bar there.

| | As run | Corrected |
|---|---|---|
| Outside 2020-23 | 20/22, miss 1.84% v 10.40% | **20/23, 1.90% v 10.67%** |
| Last 8 | 7/8, 1.09% v 4.24% | **7/8, 1.09% v 5.04%** |
| Outside, before last 8 | 13/14 | **13/15** |
| Outside, unseen | 15/16 | **15/17, 2.14% v 12.95%** |

2017Q4 becomes a loss and 2016Q4 a new win. This rests on November 2019 guidance of DKK 3,000m, which I could not confirm. With August's 2,885m, the original bar and counts stand.

2. **2016Q2 and 2016Q3 should go.** I found no DARZALEX figure from J&J on those results days. Quarters scored fall from 42 to 40, and wins over "last quarter" outside 2020-23 from 24/26 to 22/24. The headline is unchanged.
3. **Two flags are wrong.** J&J did print 2024Q4 (3,084) and 2025Q3 (3,672) on the day. The values are right.

## Still open
I found the 16% and 18% bands in print only from February 2019, after the 2018Q4 forecast date, and the $750m step only after 2017Q3's. Without those two quarters: 18/21.

## Fragility (corrected bar)
- No win is by under 0.5 points; five are by under 1. As run, one was (2017Q4).
- Leaving out 2016Q1-2018Q3 as results: 14/16. From 2020Q1, so no search-only totals even as inputs to the last-quarter ratio: 9/11, too few alone.
- Against whichever simple forecast or guidance proved closest each quarter, with hindsight: 21/26, last 8 7/8.
- The hardest simple forecast is the same if chosen on the last 8.
- 2023Q4 on the corrected basis (3,265, not 3,184): counts unchanged.
- Without the bands: 9/22 as run. They do the work.

## Did the royalty come out early?
I found no case. Genmab's notices on J&J's day give sales only. The July 2023 early figures gave total revenue, not this royalty. Event lists before 2020 are thin.

## Limits
- Sales and bands are public, so analysts can do the same sum on J&J's day. Consensus was not tested.
- Six of the last 8 were already seen; only two are clean.
- Misses reached 9.0% (2020Q1), 9.9% (2023Q1) and 6.4% (2024Q2). I did not test why.

## Figures checked
Royalty, DKK m, running totals unless a quarter is named (2019 nine months, 2,033, matched only in a search of the 2020 report):
[2016Q1 83](https://www.1stoncology.com/blog/?p=22211), [H1 168](https://www.1stoncology.com/blog/?p=22870), [9M 298](https://www.1stoncology.com/blog/?p=23332); [2017Q1 211](https://www.1stoncology.com/blog/?p=9467), [H1 454](https://www.1stoncology.com/blog/?p=10113), [9M 707](https://www.1stoncology.com/blog/?p=11544), [year 1,013](https://web.quartr.com/m/sources/s68576679270); [2018Q1 310](https://econotimes.com/Interim-Report-First-Quarter-2018-1299187), [H1 695](https://www.santelog.com/actualites-sante-nasdaq/genmab-announces-financial-results-first-half-2018), [9M 1,111](https://www.1stoncology.com/blog/?p=29343), [year 1,708](https://web.quartr.com/m/sources/s83812693914); [2019Q1 502](https://www.santelog.com/actualites-sante-nasdaq/genmab-announces-financial-results-first-quarter-2019), [H1 1,169; 2020 H1 1,652](https://web.quartr.com/m/sources/s84032417688), [2019 3,132](https://web.quartr.com/m/sources/s47057053086); [2020Q1 775](https://web.quartr.com/m/sources/s44198991803); [2020 9M 2,898; 2021 9M 4,167](https://web.quartr.com/m/sources/s67966820914); [2020 4,419; 2021 6,135](https://web.quartr.com/m/sources/s70217678414); [2022 10,056](https://web.quartr.com/m/sources/s71514207185); [2022Q3 3,049; 2023Q3 3,177; 9M 8,081](https://web.quartr.com/m/sources/s43919568919); [2023 11,265](https://web.quartr.com/m/sources/s58340977050); [correction](https://web.quartr.com/m/sources/s45462471013); [2024Q1 2,382](https://web.quartr.com/m/sources/s85352119149), [Q2 3,731](https://web.quartr.com/m/sources/s49421771123), [Q3 3,787](https://web.quartr.com/m/sources/s74187209094), [year 13,922](https://web.quartr.com/m/sources/s60424866072).

Royalty, US$ m: [currency switch; 2025 2,443](https://web.quartr.com/m/sources/s47612642733); [2025Q1 450](https://web.quartr.com/m/sources/s73973490694), [Q2 638](https://web.quartr.com/m/sources/s71632706323), [Q3 656](https://web.quartr.com/m/sources/s59712010370); [2026Q1 562](https://web.quartr.com/m/sources/s74713130865), [Q2 744](https://web.quartr.com/m/sources/s64905057921), [Q3 751](https://web.quartr.com/m/sources/s59104775935).

J&J sales, US$ m: [2016Q1 101; 2017Q1 255](https://web.quartr.com/m/sources/s43689420566), [2016Q2 108; 2017Q2 299](https://web.quartr.com/m/sources/s75385223972), [2016Q3 163; 2017Q3 317](https://web.quartr.com/m/sources/s79919998786), [2019Q3 765](https://web.quartr.com/m/sources/s80967261827), [2020 9M 2,937](https://web.quartr.com/m/sources/s70961492513), [2022 H1 3,842](https://web.quartr.com/m/sources/s84290966905), [2024Q2 2,878](https://web.quartr.com/m/sources/s43758714477), [2024Q4 3,084; 2023Q4 2,550](https://web.quartr.com/m/sources/s60836886766), [2025Q2 3,539](https://web.quartr.com/m/sources/s44117986538), [2025Q3 3,672](https://web.quartr.com/m/sources/s68083233313), [2026Q3 4,239](https://web.quartr.com/m/sources/s54181651927).

Guidance: [2018](https://web.quartr.com/m/sources/s66514834379), [2020](https://web.quartr.com/m/sources/s77034367034), [2021](https://web.quartr.com/m/sources/s76189763954), [2023](https://web.quartr.com/m/sources/s54065032536), [2024](https://web.quartr.com/m/sources/s55395471527), [2025](https://web.quartr.com/m/sources/s56264725195). Search summaries only: 2016, 2017 and 2022's range; 2019 unconfirmed.
