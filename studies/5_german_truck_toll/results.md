# Study 5: Does German truck mileage track industrial production?

## 1. Verdict

**Weak.** Truck mileage moves with German factory output in big shocks (2020) and over whole quarters, but in normal months its change has no link at all to the official production change (correlation -0.02 without 2020 to 2023), and it adds nothing a free business survey does not already give.

## 2. What was tested

Does the month's average truck toll mileage predict the month's official German industrial production change, and does it add anything beyond a business survey? Germany, January 2010 to September 2026, monthly (plus a quarterly check). Every result is shown with and without 2020 to 2023.

## 3. Data used

| Source | Series | Range | Where |
|---|---|---|---|
| German truck toll mileage index (CSV Name) | Daily index of distance driven by heavy trucks (4+ axles) on motorways, calendar and seasonally adjusted (KSB), 2021=100 | 1 Jan 2008 to 14 Nov 2026 (file published 19 Nov 2026) | [Destatis download page](https://www.destatis.de/DE/Themen/Branchen-Unternehmen/Industrie-Verarbeitendes-Gewerbe/Tabellen/Lkw-Maut-Fahrleistungsindex-Daten.html). The CSV's URL is out of date; the spreadsheet is now the "Statistischer Bericht" xlsx linked there. |
| Eurostat database (CSV Name) | `sts_inpr_m`: industrial production, Germany, B-D (industry excluding construction), seasonally and calendar adjusted, 2021=100 | to Sep 2026 | [API link](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_inpr_m?geo=DE&nace_r2=B-D&s_adj=SCA&unit=I21&format=JSON&lang=EN) |
| Eurostat database (CSV Name), **stand-in for ifo** | `ei_bsin_m_r2`: EU Commission industry confidence indicator for Germany (BS-ICI, seasonally adjusted) | to Oct 2026 | [API link](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/ei_bsin_m_r2?geo=DE&format=JSON&lang=EN) |
| Destatis press releases (outside source) | First release dates of German production, Feb to Sep 2026 data | 9 Apr to 6 Nov 2026 | Press releases [124](https://www.destatis.de/EN/Press/2026/04/PE26_124_421.html), [158](https://www.destatis.de/EN/Press/2026/05/PE26_158_421.html), [192](https://www.destatis.de/EN/Press/2026/06/PE26_192_421.html), [237](https://www.destatis.de/EN/Press/2026/07/PE26_237_421.html), [279](https://www.destatis.de/EN/Press/2026/08/PE26_279_421.html), [316](https://www.destatis.de/EN/Press/2026/09/PE26_316_421.html), [355](https://www.destatis.de/EN/Press/2026/10/PE26_355_421.html), [389](https://www.destatis.de/EN/Press/2026/11/PE26_389_421.html) |

**ifo was not available.** The ifo site answers scripted requests with a bot check ("Client Challenge" page, then HTTP 406), so it was not downloaded and not worked around. The EU Commission industry survey is a close substitute: a monthly poll of German manufacturers, out before the month ends.

## 4. Method

1. Averaged the daily adjusted mileage index by calendar month (complete months only).
2. Took monthly percentage changes of mileage and of industrial production.
3. One-day test: correlation (how closely two series move together, -1 to 1) and a straight-line fit of the production change on the mileage change. Also checked mileage shifted one or two months, and 3-month and quarterly averages.
4. Rival check: fitted the production change on the survey alone (its change and level), then survey plus mileage. Compared adjusted R² (share of the ups and downs explained, penalised for extra inputs).
5. Out-of-sample test: from 2015, forecast each month using only earlier months, and compared the typical forecast error (RMSE: root mean squared error).
6. Timing: compared when the full month of mileage is published with the production release dates.

## 5. Results

**One-day test and rival check (monthly changes)**

| | All months 2010+ | Without 2020-2023 |
|---|---|---|
| Months | 201 | 153 |
| Correlation, mileage vs production | 0.57 | **-0.02** |
| Rank correlation (ignores size of moves) | 0.16 | -0.03 |
| Months where both moved the same direction | 48% | 44% |
| Adjusted R², survey alone | 0.33 | 0.03 |
| Adjusted R², survey + mileage | 0.44 | 0.02 |
| Forecast error, survey alone (pp) | 2.68 | 1.43 |
| Forecast error, survey + mileage (pp) | 2.50 | 1.44 |
| Error cut from adding mileage | 7% | 0% |

The full-sample link comes almost entirely from spring 2020: April 2020 mileage -12.9%, production -24.1%; May +6.5% vs +10.6%. Outside 2020 to 2023 the monthly direction matches less often than a coin flip, and shifting mileage one or two months earlier or later does not help (best: 0.15).

**Smoother horizons**

| | All | Without 2020-2023 |
|---|---|---|
| 3-month vs previous 3 months, correlation | 0.75 | 0.36 |
| Quarterly, correlation | 0.83 | 0.49 |
| Quarterly adjusted R², survey → survey + mileage | 0.42 → 0.70 | 0.35 → 0.37 (mileage not significant, t = 1.5) |

So mileage does share the broad trend of output, but in normal times the survey already captures it.

**Timing.** The full month of mileage comes out **26 to 35 days (about 30) before** the official production figure. This is estimated for the eight months February to September 2026, assuming each weekly file covers data to the Saturday five days before its Thursday release, as the latest file does. Destatis itself says the delay is 5 to 12 days. But the survey comes out even earlier, near the end of the month itself.

## 6. What this means for the company ideas

The market link is not clearly positive, so the company-level step (Traton, DHL Germany volumes) was skipped as the study instructs.

- **Traton:** skip. Mileage does not track even national output month to month, let alone one truck maker's sales across many countries.
- **DHL Group:** build with caution. Mileage measures road freight directly rather than as a proxy, but Germany is a small part of the group.
- **KION Group:** skip. Warehouse equipment orders are further from motorway traffic than factory output is.
- **thyssenkrupp:** skip. There is no monthly market link to build on.
- **BASF:** skip. Chemicals move mostly by pipe, rail and barge, and the market link is absent.

## 7. Limits and next steps

- Production data is today's revised version, not the first figure published each month. A real-time test needs first-release vintages (Bundesbank real-time database).
- The daily seasonal adjustment is labelled experimental. The official monthly adjusted series (GENESIS table 42191-0001) needs a free GENESIS account (the API returned "not authorised" without one). Registering would allow a check that the daily averaging is not the problem.
- No ifo history (bot check). Download it by hand from the ifo site to swap it in. The Bundesbank Weekly Activity Index was not tested.
- Mileage includes foreign transit trucks and retail and construction freight. Monthly production swings with one-offs in single industries such as cars.
- Worth trying next: mileage as a crisis alarm only (very large drops), where it carried real information in 2020.
