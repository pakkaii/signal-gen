# Scout 22 Dec 2026: Tokyo Electron (8035) - Japan chip-equipment exports and SEAJ billings

**Verdict: GO, priority 3.** The main signal is Japan Customs exports, which a script may read. SEAJ is a side form only: its copying limits mean the owner must download it by hand or ask SEAJ.

## Figure
- **TEL quarterly consolidated net sales** (yen). TEL has a single segment, so the share of revenue is 100%. Quarters come from the supplementary "Financial Summary" slides; the summary releases are cumulative.
- **Quartr:** interim reports for every quarter from Q2 FY2015 (Oct 2014) to Q2 FY2027 (30 Oct 2026), with slides alongside. Older ones exist past the first page and were not checked.
- **Booking break.** Until March 2021, revenue was booked when set-up and testing were complete, which is customer acceptance (the ASML problem). From FY2022 (April 2021) TEL applies ASBJ 29: equipment revenue is booked when the equipment is delivered, and set-up services when set-up is done (Q4 FY2022 report, p.16; Q1 FY2022 call). So test only delivery-basis quarters.
- **Count outside 2020-23 on the delivery basis:** Q1 2024 to Q3 2026 is 11 quarters. Q4 2026 (released about early Feb 2027) makes 12. That is only just enough. The quarters before 2020 (acceptance basis) can be reported as a separate era.

## Sources
| Host | robots | Terms | Script? |
|---|---|---|---|
| www.e-stat.go.jp (customs files) | allows /en/stat-search | allowed: Government standard terms v2.0, "compatible with the Creative Commons Attribution License 4.0" | yes: file-download by statInfId, no appId (an earlier scout downloaded the Oct 2026 file) |
| www.customs.go.jp | Disallow empty | allowed: Public Data License 1.0 (copyright_e.htm) | index and search pages |
| www.seaj.or.jp | /english/statistics allowed | forbids copying: "Reproducing or copying this report ... restricted without permission of SEAJ" (statistics index) | no; hand download or permission |

- **Customs history:** e-Stat holds detailed commodity files by month for 1998-2008 and year files (monthly columns) for 2009-2025, plus Jan-Oct 2026. HS 8486 exists from HS2007. By-country files are offered as "Commodity by Country".
- **Customs publication:** the detailed file for Oct 2026 was updated 27 Nov 2026, and the e-Stat calendar lists Sep 2026 export detail on 29 Oct 2026. So each month's detail appears about 27-30 days after month end. A provisional release around the 20th may carry the principal-commodity line "semiconductor manufacturing equipment" (unverified). Past monthly versions are not kept, so values read today are revised values.
- **SEAJ publication:** billings for Japan-made chip equipment, as a 3-month moving average. The quarter total is exactly 3 x the quarter-end month's average. From the news page, 82 releases (Feb 2020 to Nov 2026) came out 18-28 days after month end (median 24). Back-number .xls files exist and were not opened. The releases give a preliminary figure, then a final one.

## Lead
- TEL's results came 30 Oct 2026, 30 Jul 2026, 30 Apr 2026 and 6 Feb 2026. In 2023-24 they came about 40 days after quarter end.
- **Customs, 2 of 3 months:** the second month's detail is out about 30 days before TEL reports. Full quarter: 0-2 days, which is no lead.
- **SEAJ full quarter:** 7-10 days before TEL reports (for example 23 Oct vs 30 Oct 2026).
- **TEL's own earlier disclosure:** no monthly sales. TEL does give half-year and full-year forecasts in yen. These imply the Q2 and Q4 figures exactly (for example the H1 FY27 forecast was 1,620,000m against an actual 1,667,455m). That guidance must be scored as a simple forecast, and it is hard to beat in those quarters.

## Booking
Pass on the delivery basis: a customs export is the shipment out of Japan, and delivery follows within days or weeks. Fail before April 2021.

## Frozen form (no fitting)
`Sales_q = X_q(m1+m2) x Sales_{q-4} / X_{q-4}(m1+m2)`
- **X** is Japan's exports of all HS 8486 subheadings, all destinations, in yen, summing the first two months of the quarter.
- **Why q-4:** the project's default for a seasonal ratio. It keeps the same months each year and needs no fitting.
- **Forecast date:** the day e-Stat posts the quarter's second-month export detail, about the last days of month 3. Only TEL figures published by then may be used.

**Side forms:**
1. The same form on all 3 months of customs exports (no lead; information only).
2. SEAJ: `X_q = 3 x the 3-month average for the quarter-end month` (preliminary value), same ratio. This needs the owner to download SEAJ by hand or get its permission.

## Risks
- Only 11-12 delivery-basis quarters.
- Guidance beats a lot.
- TEL's share of exports drifts (AI boom, China export controls, rivals Screen and Kokusai).
- Exports leave out TEL's sales in Japan and its overseas-made tools. Field Solutions (services and parts) are only partly in 8486.90.
- History is in revised values.
- The 2026 Kumamoto earthquake disrupted production.

## Requests (22 Dec 2026, net.py, logged)
- **SEAJ:** robots.txt; /english/; /; /english/news/; /sitemap.html; /english/statistics/index.html.
- **Customs:** robots.txt; copyright_e.htm.
- **e-Stat:** robots.txt; /en/terms-of-use.
- No data files were downloaded. Script: notes/scout1222_tokyo_electron_fetch.py.

## Figures seen
- **TEL, Quartr Q2 FY2027 report:**
  - H1 FY27 net sales 1,667,455m (H1 FY26 1,179,668m)
  - H1 forecast 1,620,000m
  - FY26 net sales 2,443,533m
  - FY27 forecast 3,700,000m
- **TEL, past figures seen by accident in Quartr search snippets:**
  - FY2021 quarterly net sales 314.8 / 353.3 / 291.7 / 439.2bn
  - Q1 FY2022 452.0bn
  - Yearly FY19-23: 1,278.2 / 1,127.2 / 1,399.1 / 2,003.8 / 2,209.0bn
  - New-equipment sales FY24-26: 1,372.7 / 1,775.4 / 1,861.1bn
  - Quarterly new-equipment sales Q3 FY21 to Q4 FY23
- **SEAJ (web search):** Mar 2026 final 480,182m; Apr 2026 preliminary 510,155m.
- **Customs:** Japan's 2026 monthly HS 8486 export lines (earlier scout file); for example 8486.20 Jan-Oct 2,847,721,204 (unit thought to be thousand yen, unverified).
