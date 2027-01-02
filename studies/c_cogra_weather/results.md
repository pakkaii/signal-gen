# Cogra: does a cold quarter tell us the sales of a wood-pellet maker?

*Written 2 January 2027. Independently reviewed the same day: score rebuilt, skip confirmed (`review.md`). Corrections are marked with their date.*

**Verdict: skip.** Revenue a year ago, moved by how much colder or warmer the quarter was, missed by 36.9% on average. The hardest simple forecast missed by 19.5%. Our formula was closer in only 4 of 12 quarters, and in 2 of the last 8. With the weather known only up to 10 days before the quarter's end, the verdict is the same: skip.

Weather does matter a little. It is just much smaller than everything else that moves this company: a typical quarter's sales were about 36% away from a year before, while the weather explained a move of about 7%.

## The company and the idea

Cogra, in Mende in the south of France, presses sawdust into wood pellets, small sticks burnt in stoves and boilers to heat homes. It also sells the stoves. It is very small: revenue was EUR 42.4 million in the year to June 2026, and EUR 51.2 million in the highest year seen (to June 2023). Its shares are on Euronext Growth Paris and are thought to trade little (unverified; no source opened gives the daily trade).

It prints its revenue every quarter, 3 to 11 days after the quarter ends. The idea: people burn more pellets when it is cold, and the temperature is public the same day.

"Degree days" measure cold: for each day, how many degrees the average temperature was below 17 C, added up over the quarter.

## What was compared

Main formula, fixed before any temperature was opened:

> revenue a year ago x (1 + 0.8 x change in degree days / the larger of last year's degree days and a quarter of a normal year's)

- The 0.8 comes from outside: pellets were 84% of sales in July to December 2019, nearly all burnt for room heating.
- The "larger of" part is one rule for all seasons. In summer there are so few degree days that a plain percentage would be wild, and people are stocking up, not burning.
- The simple forecasts were 13 plain rules (last quarter, averages, a year ago, a year ago x recent growth and so on), all their half-and-half mixes, and all of these moved by public prices (imported pellets, European gas) or by "normal weather": 392 in all.

## Result

Miss = average distance from the printed figure. First number: share of the quarter itself. Second: share of the average quarter.

| | 12 quarters with their own dated notice | 20 quarters, wider view |
|---|---|---|
| **Our formula** | **36.9% / 35.3%** | **30.2% / 30.4%** |
| Hardest simple forecast | 19.5% / 18.4% | 15.7% / 15.7% |
| Won against it | 4 of 12, last 8: 2 | 6 of 20, last 8: 2 |
| Hardest plain single rule (a year ago x latest growth) | 28.6% / 25.7% | 22.3% / 21.1% |
| Won against it | 4 of 12, last 8: 2 | 7 of 20, last 8: 3 |
| Same quarter a year ago | 39.1% / 36.3% | 31.5% / 30.7% |
| Our formula, weather up to 10 days before the end | 36.8% / 35.3% | 30.1% / 30.3% |

- The hardest forecast on the 12 is half "average of the same quarter in the last three years" and half "a year ago x latest growth", moved by the import price of pellets. With 392 tried, some luck is in it. But our formula also loses to the simplest growth rule.
- **Without any price step** the best rival misses by 26.3% / 21.9%. Still far better than ours.
- **Shorter forms of our formula (second grade):** slope 1: 36.9%; slope 0.4: 37.9%; no floor: 55.4%; three stations near Mende: 36.9%; against normal weather: 37.5%. None helps.
- **Side versions with growth added:** 27.2%, 30.8% and, with last quarter's growth cleaned of its own weather, 23.0% (won 6 of 12). All still behind the hardest rival.

**Winter quarters only** (second view, never the verdict): 33.7% against 18.8%, won 0 of 7; in the wider view 30.0% against 17.5%, won 2 of 11.

**By era** (wider view): to 2019, 17.8% against 12.8%, won 4 of 10. From 2024, 42.7% against 16.0%, won 2 of 10. **2023, kept apart:** two quarters, 30.2%, both lost.

### The 12 quarters (EUR million; values open licence, sources below)

| Quarter | Notice | Days after | Printed | Our forecast | A year ago | Degree days: now, a year ago |
|---|---|---|---|---|---|---|
| Jan to Mar 2017 | 11 Apr | 11 | 5.73 | 3.17 | 3.18 | 925, 929 |
| Oct to Dec 2018 | 8 Jan | 8 | 8.84 | 7.27 | 7.88 | 674, 746 |
| Jan to Mar 2019 | 3 Apr | 3 | 6.54 | 6.65 | 7.10 | 902, 981 |
| Apr to Jun 2019 | 4 Jul | 4 | 4.01 | 3.57 | 2.97 | 317, 194 |
| Jan to Mar 2024 | 8 Apr | 8 | 7.7 | 15.86 | 17.0 | 808, 882 |
| Apr to Jun 2024 | 8 Jul | 8 | 4.6 | 9.01 | 8.8 | 259, 245 |
| Jul to Sep 2024 | 8 Oct | 8 | 8.5 | 13.93 | 13.1 | 58, 21 |
| Jan to Mar 2025 | 8 Apr | 8 | 11.5 | 8.45 | 7.7 | 907, 808 |
| Apr to Jun 2025 | 8 Jul | 8 | 4.1 | 4.03 | 4.6 | 188, 259 |
| Oct to Dec 2025 | 6 Jan | 6 | 12.7 | 10.40 | 10.3 | 673, 665 |
| Jan to Mar 2026 | 8 Apr | 8 | 13.6 | 10.69 | 11.5 | 827, 907 |
| Apr to Jun 2026 | 8 Jul | 8 | 6.2 | 4.05 | 4.1 | 181, 188 |

## Why it fails

1. **Dealers' stocks and prices swamp the weather.** January to March 2024 was 8% milder than the year before, and sales fell 55%. The company itself named full stocks at dealers, heavy imports and falling prices, besides the mild winter.
2. **Growth.** New customers, a third plant and the recovery from 2025 moved sales by 18% to 55% in several quarters. In January to March 2026 it was milder than a year before and sales rose 18%.
3. **The formula has no growth in it.** That was how the test was set, and it costs a lot.

## What was seen after the score

None of this changes the verdict.

- Put on top of other rules, this quarter's weather usually helps a little. "A year ago x latest growth" falls from 28.6% to 22.3% and is improved in 10 of 12 quarters (13 of 20 in the wider view). The hardest rival itself falls from 19.5% to 15.8%, improved in 8 of 12 (wider view: 15.7% to 14.4%, 10 of 20).
- These pairs were looked at after the score, on the same few quarters, so they are a hint and not evidence. They could only be tested on new quarters, and four a year arrive.
- *Added 2 January 2027 (review), hindsight only:* our formula x half the latest growth, moved also by the import price of pellets, would have said caution (14.9% / 15.1% on the 12, won 7; 14.0% / 14.0% on the 20, won 12). It was picked after the score from 364 pairs, and leaving out any one of 4 of the 12 quarters turns it back to skip.
- Leaving out January to June 2024 does not rescue the formula: 24.1% against 14.9%, won 3 of 10.

## Lead

Short by nature. The quarter's weather is complete the evening it ends, and the notice comes 3 to 11 days later. With weather up to 10 days before the end, the lead is 13 to 21 days, and nothing is lost. In the 2026 file, station readings at the end of September were entered within minutes. That the older readings were openly available at the time is likely but unverified: today's yearly files were rewritten in August 2026. *Added 2 January 2027 (review): entry times in the files show the same for three counted quarters, October 2025 to June 2026. Earlier counted quarters carry no entry time.*

## Seen before the freeze

- **Revenue:** nearly every quarter from July 2015 to September 2026, by the scouts and by me, together with the scouts' misses for about ten simple forecasts.
- **Weather:** no temperature. Only words in the company's notices: a colder start to winter 2016/17, a mild February and March 2017, a very cold March 2018, a warm March 2019, a mild winter 2023/24, a rather cold start to 2026. General memory of French winters cannot be excluded.
- No counted quarter was seen in numbers on both sides.

## Doubts

- **Exactly 12 quarters,** the bare minimum. The 8 extra in the wider view stand in later archive papers, and their own notices were not found. Both views say skip.
- Two old quarters used only inside the simple forecasts (April to June 2016 and 2017) come from search extracts, unverified.
- April to June 2025 was first printed as 4.1 and later as 4.0. The first was used; with 4.0 nothing changes.
- The pellet import price of the quarter before may not always have been out on the forecast day (Eurostat is about three months late today). ~~This favours the rival.~~ Without it the verdict is the same. *Correction, 2 January 2027 (review): a later price does not weaken the rival. With the price one more quarter old, the hardest forecast misses by less (16.5% on the 12, 14.7% on the 20). Still skip.*
- The 2025 and 2026 weather files hold many more stations than before. Only the 28 stations with full records since 2010 were used.

## Slips

- The French archive was asked 43 times, against a budget of about 40. Five files were opened by guess from the lists of names and belonged to other companies, and five more were Cogra papers without revenue.
- Five of the archive's month folders do not exist (404).
- Both Quartr calls were spent finding that Quartr does not cover Cogra.
- The web searches meant to find dates also showed revenue figures, all of them already seen by the scouts.
- The scorer was tried on made-up numbers in a temporary folder of this computer before the freeze. That small folder is still there: a safety check stopped its removal.
- *Added 2 January 2027 (review):* the first four weather files (2010 to 2013) were downloaded in the 46 seconds before the rules were committed. They hold no counted quarter and no year-ago quarter of one.
- The French archive's terms and robots file were not read again; the scouts' reading was relied on.

## Clock (2 January 2027, this computer's clock)

| Time | Step | Commit |
|---|---|---|
| 14:35 | start, reading, notices collected | |
| 14:50:14 | rules, simple forecasts, bar and scorer | b3c4543 |
| 14:53:30 | inputs | db26716 |
| 14:54:32 | first score, unchanged (`out_first.txt`) | deb29ad |
| after | later checks (`out_later.txt`) and this page | next commit |

## Sources and terms

- **Revenue notices:** the French state's archive of company notices (DILA), echanges.dila.gouv.fr/OPENDATA/AMF, open licence. Document for each value in `revenue.csv`. Nothing was taken from www.cogra.fr.
- **Temperatures:** Meteo-France, "Archive SYNOP OMM", listed on data.gouv.fr under the French open licence (Licence Ouverte v2), files on meteofrance.s3.sbg.io.cloud.ovh.net, which has no robots file (404). The daily climate files named by the scout had no 2025 file, so this archive on the same host was used. Own averages in `degree_days.csv`, stations in `stations.csv`.
- **Prices:** Eurostat (French imports of wood pellets, code 440131) and the World Bank's monthly commodity prices, both already on disk.

The next notice is due on 11 January 2027. No figure for October to December 2026 was worked out: the weather script stops at 30 September 2026.

Forecasts of a reported figure, not investment advice.
