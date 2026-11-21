# Vale: do Brazil's iron ore exports forecast Vale's quarterly iron ore sales?

## Verdict

**skip:** Brazil's monthly export tonnes do not beat the simple forecasts for Vale's quarterly iron ore sales. The best version (national exports' growth) won 14 and 17 of 31 quarters outside 2020 to 2023, missing by 5.4 points against 5.5 and 6.2. In the last nine quarters it lost to "same as a year ago" (4.9 against 3.9). Production fits better: **build with caution** for that figure only.

## What was tested

- **Figure:** Vale's quarterly iron ore sales in thousand tonnes: fines (including ore bought from third parties) plus pellets plus run-of-mine (ROM, unprocessed ore sold in Brazil). This is the total Vale headlines from 2024. Fines and pellets were also tested on their own. A second figure was iron ore production.
- **Target:** year-on-year growth. Each quarter is compared with the year-ago value printed in the same release, so both are on one basis.
- **Periods:** Q1 2015 to Q3 2026, 47 quarters (31 outside 2020 to 2023). The production figure has 33 usable quarters.

## Data used

- **Comex Stat (Brazil)** (CSV Name): monthly exports of heading 2601, January 2013 to October 2026, by state of origin, port and product code. Fines are code 2601.11; pellets are 2601.12. Source: the keyless API `https://api-comexstat.mdic.gov.br/general`. MDIC's terms are Creative Commons BY-ND.
- **IMF PortWatch** (CSV Name): daily dry-bulk calls and estimated export tonnes at Tubarão, Itaqui (the São Luís/Ponta da Madeira complex) and Guaíba Island, January 2019 to November 2026.
- **Vale 6-Ks on SEC EDGAR** (CSV Name: SEC EDGAR APIs): every 6-K since October 2014 was listed, and 423 documents (production reports, results releases and other long texts on iron ore) were read. Each value's source URL is in `reported.csv`.
- **Outside sources, for publication dates only:** news reports of Brazil's monthly trade releases. Exame (2 April 2018), IstoÉ Dinheiro (6 October 2025) and Tribuna do Sertão (6 November 2026).

## Method

1. The signals were the quarterly sums of monthly export tonnes for three groups:
   - **Vale-only routes:** Pará and Maranhão via São Luís; Espírito Santo and Minas Gerais via Vitória/Tubarão.
   - **The same plus Itaguaí**, which Vale shares with CSN and others.
   - **The national total.**
2. Forecasts, all fitted only on earlier quarters:
   - (a) Vale grows as fast as exports.
   - (b) Exports times last quarter's ratio of sales to exports.
   - (c) A one-month-earlier export window, because ore sold on delivered terms is often booked on arrival in Asia.
   - (d) A fines-plus-pellets split.
   - (e) PortWatch tonnes.
3. Simple forecasts: S1, "same growth as last quarter"; S2, "same as a year ago" (zero growth).
4. **28 versions in all.** Misses are in percentage points (pp).

## Results

Total sales, forecast (a). Each cell shows quarters won, then the average miss, signal against simple:

| Cut | National vs S1 | National vs S2 | Vale-only vs S1 | Vale-only vs S2 | PortWatch vs S2 |
|---|---|---|---|---|---|
| All (47) | 24; 5.9 v 5.9 | 25; 5.9 v 6.4 | 20; 6.1 v 5.9 | 27; 6.1 v 6.4 | 17/27; 5.8 v 6.1 |
| Without 2020-23 (31) | 14; 5.4 v 5.5 | 17; 5.4 v 6.2 | 12; 6.2 v 5.5 | 17; 6.2 v 6.2 | 8/11; 4.1 v 5.2 |
| 2015-19 (20) | 7; 5.7 v 4.7 | 10; 5.7 v 6.8 | 7; 6.0 v 4.7 | 12; 6.0 v 6.8 | none |
| 2024 on (11) | 7; 4.8 v 6.8 | 7; 4.8 v 5.2 | 5; 6.4 v 6.8 | 5; 6.4 v 5.2 | 8; 4.1 v 5.2 |
| Last 9 | 5; 4.9 v 5.6 | 5; 4.9 v 3.9 | 4; 6.0 v 5.6 | 4; 6.0 v 3.9 | 6; 4.6 v 3.9 |

- **Correlation of export growth with sales growth:** 0.58 outside 2020 to 2023 for both the Vale-only and national signals. In 2024 to 2026 it was 0.07 for Vale-only and 0.57 for national.
- **Ratio forecast (b):** much worse. The Vale-only version won 11 of 31 outside 2020 to 2023 (8.1 against 5.5).
- **Other versions:** the lagged window, the split and fines alone all lost.
- **Pellets:** missed by 10 to 16 points.

**Production** (export growth as production growth):

| Cut | National vs S1 | National vs S2 | Vale-only vs S1 | Vale-only vs S2 |
|---|---|---|---|---|
| All | 15/21; 2.9 v 5.0 | 21/32; 3.9 v 6.2 | 11/21; 4.4 v 5.0 | 20/32; 4.5 v 6.2 |
| Without 2020-23 | 6/11; 2.9 v 3.5 | 12/19; 4.2 v 5.8 | 7/11; 2.4 v 3.5 | 14/19; 3.6 v 5.8 |
| Last 9 | 4/7; 3.2 v 3.7 | 6/9; 3.3 v 4.3 | 6/7; 2.0 v 3.7 | 6/9; 2.3 v 4.3 |

Production beats both simple forecasts on average, but it does not win 70% of quarters against both. That makes it build with caution, especially after 28 versions.

**The pitfall, measured:**
- Vale-only routes carry 63 to 73% of Brazil's export tonnes, falling from about 70% before 2020 to about 63% since 2023.
- Vale's total sales equal 76 to 94% of the national export total. That total includes pellets from Oman, Brazilian domestic sales and ore blended at Asian ports.
- Sales exceeded Vale-route exports by 17.3 Mt a quarter on average (range 4 to 33 Mt). The gap changed by 8.4 Mt from one quarter to the next.
- The ratio of sales to exports moves 11% of its level each quarter, against 3.6% for Sands China's share.
- Year-on-year, sales growth and export growth differ by 6.2 pp on average.
- Vale's reports describe in-transit stocks being built and drawn down (for example in 4Q22). 4Q24 is a clear case: exports +4%, sales −10%.

**Guidance:**
- Vale guides annual production only (and, in 2019, annual sales). The guidance is in the production reports on EDGAR.
- The fourth quarter implied by Vale's annual guidance in the Q3 reports was checked for 2021, 2022, 2024 and 2025. It missed by 7.1 pp on average, against 2.9 for national exports and 3.5 for "same as a year ago". Vale tends to finish at the low end of its range.

## Lead

- **Vale first publishes** the quarter's sales in its production and sales report, a median 26 days after quarter end (22 since 2024; range 14 to 87).
- **Earlier releases:** before 2018 the sales figures first appeared in the results release. From 3Q26 Vale combined the production report and the results release (30 October 2026).
- **No company figure comes earlier:** there are no monthly figures or mid-quarter updates.
- **Comex Stat** posts each month together with the monthly trade release. That was the first working day of the next month in 2018 and 2019, and about the sixth day in 2025 and 2026; the API stamp for October 2026 is 6 November.
- **Lead:** about 15 to 25 days (about 16 since 2024).
- **Weekly trade release:** it gives national iron ore tonnes for the month so far. Its host (balanca.economia.gov.br) refused connections from this machine, so it is not scriptable here.
- **PortWatch** is about a week behind.

## Limits and next steps

- **Seven quarters were rebuilt from the next quarter's report** (2017Q2, 2018Q2, 2022Q2, 2023Q1, 2023Q3, 2024Q4; for 2025Q2 only the date). Their release dates are the filing dates of their image-only 6-Ks. SEC refuses image downloads from a tool without contact details, and that was not worked around.
- **Basis changes:** 2023 reports exclude the Midwestern System from history, which leaves a bias of about 1 to 2 pp in 2022Q2.
- **Comex Stat data are the current vintage, not first releases.** One check matched: September 2020 is 37.47 Mt both in a Reuters report a year later and today.
- **Production has gaps** where tables came out scrambled.
- **Next step:** test exports against production in a forecast that sits beside Vale's own sales mix.

Files: `get_data.py`, `build_reported.py` (makes `reported.csv`, `reported_wide.csv`, `guidance_mentions.csv`), `signals.py`, `analyse.py`, `analyse_output.txt`, `summary.csv`, `comparison.csv`.
