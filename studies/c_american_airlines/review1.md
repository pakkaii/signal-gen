# Review 1: American Airlines fuel price backtest (22 Dec 2026)

Own code: `review1.py` (written from the two frozen files; imports nothing from `score.py`). No fetches from sec.gov, bts.gov, eia.gov or FRED. Dates below were read in search-result text, not on the BTS pages.

**Recommended verdict: caution.** The arithmetic is right. The claim that month 2 is always public by day 8 is wrong for 5 of the 18 quarters.

## 1. Rebuild
12 of 18, last 8 5 of 8, miss 1.91% v 2.55%: caution. Every forecast matches `periods.csv` to 4 decimals, same wins. No departure from the frozen rules found in `score.py`: dates, spread quarters (only those already reported), benchmark choice and diesel months are as written. The only look-ahead is the BTS posting date and later BTS revisions.

## 2. When month 2 was public (limit: quarter end + 8 days)
| Quarter | Month | Out | Limit | State |
|---|---|---|---|---|
| 2018Q2 | May 2018 | not found (due 2 to 13 Jul) | 8 Jul | unknown |
| 2018Q3 | Aug 2018 | 4 Oct 2018 (scheduled) | 8 Oct | in time |
| 2018Q4 | Nov 2018 | 4 Feb 2019 (scheduled) | 8 Jan | LATE, after results on 24 Jan |
| 2019Q1 | Feb 2019 | 3 Apr 2019 | 8 Apr | in time |
| 2019Q2 | May 2019 | 10 Jul 2019 | 8 Jul | LATE by 2 days |
| 2019Q3 | Aug 2019 | 3 Oct 2019 | 8 Oct | in time |
| 2019Q4 | Nov 2019 | not found | 8 Jan | unknown |
| 2024Q1 | Feb 2024 | 8 Apr 2024 | 8 Apr | same day |
| 2024Q2 | May 2024 | 9 Jul 2024 | 8 Jul | LATE by 1 day |
| 2024Q3 | Aug 2024 | 7 Oct 2024 | 8 Oct | in time |
| 2024Q4 | Nov 2024 | 13 Jan 2025 | 8 Jan | LATE by 5 days |
| 2025Q1 | Feb 2025 | 7 Apr 2025 | 8 Apr | in time |
| 2025Q2 | May 2025 | 8 Jul 2025 | 8 Jul | same day |
| 2025Q3 | Aug 2025 | 3 Oct 2025 | 8 Oct | in time |
| 2025Q4 | Nov 2025 | 12 Jan 2026 | 8 Jan | LATE by 4 days |
| 2026Q1 | Feb 2026 | 6 Apr 2026 | 8 Apr | in time |
| 2026Q2 | May 2026 | 7 Jul 2026 | 8 Jul | in time |
| 2026Q3 | Aug 2026 | 5 Oct 2026 | 8 Oct | in time |

All three October to December quarters with a date were late, so a January forecast on day 8 should be assumed to have month 1 only. The BTS data page may have been updated before the press release; not checked. That month 1 was public by day 8 is assumed.

| Version | Wins | Last 8 | Miss v bar | Verdict by the letter |
|---|---|---|---|---|
| As scored | 12/18 | 5/8 | 1.91 v 2.55 | caution |
| Late quarters use month 1 only (`a_month1`) | 13/18 | 6/8 | 1.90 v 2.55 | pass |
| Late quarter counts as no win | 10/18 | 4/8 | n/a | caution at best |
| Late quarters left out | 10/13 | 4/6 | 1.71 v 2.64 | caution |
| Month 1 only in every quarter | 11/18 | 6/8 | 2.53 v 2.55 | skip |
| Wait to day 14, bar = guidance known by then | 11/18 | 5/8 | 2.03 v 2.24 | skip |

The 13/18 is luck, not evidence: 2024Q2 and 2025Q4 turn into wins because the newer figure is thrown away, and 2018Q4 turns into a loss. The frozen files also say side forms never decide.

**Revisions.** Month 1 and 2 prices seen in search text equal today's file to the cent for every quarter where found (some come from a later BTS notice, not the first one). Three other months were revised: Feb 2018 2.06 to 2.03, Mar 2018 1.99 to 1.96, Mar 2026 3.13 to 3.17. They enter through the spread. With the first prints, 2018Q2 goes from 2.212 to 2.197 and becomes a loss: 11/18, or 12/18 with late quarters on month 1 (caution both ways; 13/18 again if the two not-found quarters also use month 1). When BTS revised those months is not known.

## 3. Inputs
- Eight reported values checked against the releases on disk (2018Q2, 2018Q4, 2019Q4, 2024Q3, 2025Q2, 2025Q4, 2026Q1, 2026Q3): all match.
- Guidance: search text of the filings confirms 2018Q2 (26 Apr and 11 Jul), 2018Q3 (26 Jul and 9 Oct), 2019Q4 (24 Oct) and 2024Q2 (28 May). 2026Q2 $4.00 and 2026Q3 $3.75 are in the releases on disk; 2026Q1 $2.75 is on the 17 Mar 2026 slide. So 26 Apr 2018 is confirmed, not just assumed. The other rows were not re-checked.
- The post-quarter updates of 2018-19 came on day 9 to 11, just after day 8. A forecast date three days later would face a much tighter bar.
- 5 Dec 2024 update: the guidance table seen in search text has no fuel price, so 2024Q4 stands. 16 Sep 2026 conference: the finance chief said July and August fuel was close to guidance and September a little higher; no number.
- 2025: no fuel price per gallon in the four results-day slide decks behind the 2025 quarters, the March 2025 deck, the results calls or the conference calls (keyword search of transcripts). A separate "investor update" exhibit was filed with the 2025 results and could not be read: **unverified**.

## 4. Fresher benchmark (exploratory)
- As asked (midpoint + quarter-average diesel minus the 5 trading days before): miss 4.10% on 14 quarters, worse than plain guidance (1.89%). The form beats it 10 of 14. It fails in 2026Q1 because guidance given on 17 March already contained most of the quarter.
- Better version (only days after the guidance are moved): miss 2.23%, still worse than plain guidance. The form beats it 8 of 14, 1.86% v 2.23%.
- With last quarter + diesel change where there is no guidance: 10 of 18, last 8 3 of 8, 1.91% v 2.35%: caution.
Plain guidance is therefore a fair and harder bar where it exists. The weak spot is 2025, where the bar is last quarter's price.

## 5. Fragility
- **To pass:** one more win. Nearest losses: 2019Q4 (0.23 points), 2026Q2 (0.32), 2019Q2 (0.64). Dropping 2026Q1 alone also gives a pass (12/17).
- **To skip:** four fewer wins, or a miss ratio above 0.90 (now 0.75; 0.56 to 0.84 dropping any one quarter).
- **The real weak point:** in the 14 guidance quarters the form wins 9 but its miss is level (1.86% v 1.89%), which alone is a skip. The margin comes from 2025, where it wins 3 of 4 against last quarter's price. If 2025 used last quarter + diesel change as the bar: 11/18, 1.91% v 2.09%, skip. If unread 2025 guidance had been exact: 9/18, skip.
- 2026Q1 (8.8 points worse than guidance) shows the main risk: diesel jumped far more than jet fuel paid in month 3.

## Sources (read as search-result text)
BTS newsroom releases: [Feb 2024](https://www.bts.gov/newsroom/us-airlines-february-2024-fuel-cost-gallon-48-january-2024-aviation-fuel-consumption-79), [May 2024](https://www.bts.gov/newsroom/us-airlines-may-2024-fuel-cost-gallon-down-38-april-2024-aviation-fuel-consumption-40-pre), [Aug 2024](https://www.bts.gov/newsroom/us-airlines-august-2024-fuel-cost-gallon-down-43-july-2024-aviation-fuel-consumption-19), [Nov 2024](https://content.govdelivery.com/accounts/USDOT/bulletins/3cc3897), [Feb 2025](https://www.bts.gov/newsroom/us-airlines-february-2025-fuel-cost-gallon-11-january-2025-aviation-fuel-consumption-20), [May 2025](https://www.bts.gov/newsroom/us-airlines-may-2025-aviation-fuel-consumption-40-and-fuel-cost-gallon-down-41-april-2025), [Aug 2025](https://www.bts.gov/newsroom/us-airlines-august-2025-aviation-fuel-consumption-down-47-and-fuel-cost-gallon-down-18), [Nov 2025](https://www.bts.gov/newsroom/us-airlines-november-2025-aviation-fuel-consumption-down-78-and-fuel-cost-gallon-32), [Feb 2026](https://airfreight.news/articles/full/u.s-airlines-february-2026-aviation-fuel-cost-down-4.7), [Mar 2026](https://www.bts.gov/newsroom/us-airlines-march-2026-aviation-fuel-cost-564-consumption-195-and-fuel-cost-gallon-309), [May 2026](https://www.bts.gov/newsroom/us-airlines-may-2026-aviation-fuel-cost-30-consumption-35-and-fuel-cost-gallon-down-05), [Aug 2026](https://www.bts.gov/newsroom/us-airlines-august-2026-aviation-fuel-cost-48-consumption-down-44-and-fuel-cost-gallon-95).
BTS two-week outlooks: [Jun 2018](https://content.govdelivery.com/accounts/USDOT/bulletins/1f416db), [Jul 2018](https://content.govdelivery.com/accounts/USDOT/bulletins/1fb7b38), [Oct 2018](https://newsfromemail.blogspot.com/2018/10/bureau-of-transportation-statistics.html), [Jan 2019](https://content.govdelivery.com/accounts/USDOT/bulletins/22ced82), [Apr 2019](https://content.govdelivery.com/accounts/USDOT/bulletins/23b0ab0), [Jul 2019](https://content.govdelivery.com/accounts/USDOT/bulletins/2531767), [Oct 2019](https://content.govdelivery.com/accounts/USDOT/bulletins/262da1d).
Company, 2025 decks: [Jan](https://web.quartr.com/m/documents/1824768), [Mar](https://web.quartr.com/m/documents/1866467), [Apr](https://web.quartr.com/m/documents/1901224), [Jul](https://web.quartr.com/m/documents/2030923), [Oct](https://web.quartr.com/m/documents/2198386); [Mar 2026 slide](https://web.quartr.com/m/sources/s44685201926); [Sep 2026 conference](https://web.quartr.com/m/sources/s53780103362506088569067).
