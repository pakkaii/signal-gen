# Scout 22 Dec 2026: Fanuc (6954 Tokyo), JMTBA machine tool orders

**Verdict: GO, priority 2.** Testable now from files already on disk plus Quartr. No new web requests are needed.

## Figure
- **The figure: FA division orders received** (CNCs, servos, lasers), quarterly, in billion yen, from the "Consolidated Orders by Division" slide. It is an orders figure matched against an orders signal.
- **Share of revenue:** FA sales were 23.1-25.8% of sales in Jul-Sep 2025 to Jul-Sep 2026, so above the 15% bar. FA orders were 23.7-36.7% of orders over the same quarters.
- **Not chosen:** total orders (the Robot division, 34-45%, follows car and general-industry spending) and FA sales (CNCs are shipped months after the builder takes the order).
- **Quartr:** slides and the English results summary for every quarter from Jul 2018 (results for FY2018 Q1) to 23 Oct 2026, which is 34 releases. The search shows the orders-by-division slide in every deck from 2018-19, and each deck shows 5 quarters, so the history starts Apr-Jun 2017.
- **Quarters outside 2020-23 that the year-ago form can score:** 7 (Apr-Jun 2018 to Oct-Dec 2019) plus 11 (Jan-Mar 2024 to Jul-Sep 2026) = **18**. The last 8 are Oct-Dec 2024 to Jul-Sep 2026.
- **Two cautions on the old decks:** they are bar charts, so their labels must be read carefully, and before about 2020 the title reads "FA & ROBOT & ROBOMACHINE", so the total-orders definition changed. The FA definition looks the same (unverified).

## Signal
- **JMTBA monthly orders** (total, domestic and foreign), reused from `studies/c_okuma/data/jmtba_monthly.csv` (final reports, Jan 2014 to Sep 2026, with posting dates) and `jmtba_prelim.csv` (preliminary reports, 100 months from Internet Archive copies plus the newest).
- **Access:** jmtba.or.jp robots.txt blocks only `/wjmtbap/wp-admin/`. The site has no terms-of-use, site-policy or copyright page (I checked the footer and the sitemap). The only rights text is the footer line "© 2023 jmtba inc".
- **Terms verdict: allowed.** No restriction was found.
- **Publication:** the preliminary report comes out 9-17 days after the month ends. The final report comes out about 4-6 weeks later.
- **Newest:** the November 2026 preliminary report is posted. The next one, for December, is set for 13 Jan 2027 after 15:00.
- **Fanuc is a JMTBA member** (listed as ファナック株式会社), so its ROBODRILL machines are probably inside the totals. CNCs are not.

## Lead
- **Fanuc reports 23-31 days after quarter end.** In the 24 quarters with a known date, the third month's preliminary report came out **11-22 days before** Fanuc's release (median about 15).
- **The final report for month 2 was always out before Fanuc's release.** The final report for month 3 usually came after it.
- **No earlier company disclosure:** Fanuc publishes no monthly or quarter-to-date orders. Its guidance covers sales and profit for the full year only, given on results day. The Quartr document list holds only results-day documents. So the lead is real.

## Booking
Orders on both sides, so the matching check passes. A builder orders CNCs when its own machine orders arrive, or ahead of them in booms. Open risk: when lead times stretch, builders order CNCs earlier than their own orders arrive.

## Frozen form (no fitting)
**FA_orders_q = JMTBA_total_q x (FA_orders_{q-4} / JMTBA_total_{q-4})**

- **Why:** orders are seasonal (March is Japan's fiscal year-end), and for a seasonal ratio the protocol's no-fit default is the year-earlier ratio. The total is used because about 79% of FA sales go outside Japan, and Fanuc gives no regional split of FA orders.
- **Forecast date:** the day the third month's preliminary report is posted. For each month, use the final report if it was posted before that day, otherwise the preliminary. Also score a 2-of-3 cut (months 1-2 against the same months a year earlier) on the day month 2's preliminary report is posted.
- **Inputs must be public:** FA_orders_{q-4} only as printed in a deck released before the forecast date.
- **Side forms (at most 2):**
  - (a) the same form with last quarter's ratio, FA_{q-1}/JMTBA_{q-1};
  - (b) FA + Robomachine orders, with the same form.
- **Simple forecasts:** same as last quarter (level), same as a year ago, same growth as last quarter, and the 2-year seasonal average.

## Risks
- **Partly a market-share signal:** JMTBA covers Japanese builders only. FA sales in Jul-Sep 2026: China 42.6%, Asia excluding China 26.7%, Japan 21.1%. Chinese, Taiwanese and Korean builders are outside JMTBA.
- **Drift in the newest quarter:** in Jul-Sep 2026, JMTBA was +58.4% year on year but FA orders were +130.1%. The ratio may be drifting, or builders may be placing orders early.
- **18 quarters is just above 12;** a few flips could decide the result.
- **Comparatives for Apr 2017-Mar 2018 come from the Jul 2018 deck,** not the first release, so they may have been restated.
- **Optional:** China NBS robot output is not used (the site is often unreachable, and it is a Robot-division signal).
- **Optional:** Fanuc's own IR site might extend the history to before 2017. Its robots file and terms were not read.

## Figures seen (disclosed)
- **Q2 FY2026 slides (Quartr 4265803, pages 1-32):** sales, profit and FX by quarter and half-year; sales and orders by division and by region for Jul-Sep 2025 to Jul-Sep 2026; division sales by region; the full-year forecast.
- **One Quartr search for "Orders by Division" (slides up to Mar 2020)** returned chart text from 7 decks covering Apr-Jun 2017 to Oct-Dec 2019. **This goes beyond the latest 1-2 quarters.** The text was jumbled and was not analysed, and the form above was chosen on prior grounds (the Okuma precedent and the protocol default).
- **JMTBA year-on-year growth** for Apr-Jun and Jul-Sep 2026, computed from the signal file.

## Requests made
- **WebFetch (5):** jmtba.or.jp robots.txt, the home page, sitemap, /statistics/ and /memberlist/company/.
- **WebSearch (1).**
- **Quartr:** search_companies, list_documents (x2), read_document (4265803), search_documents (x1).
- **No net.fetch scripts and no data downloads.**
