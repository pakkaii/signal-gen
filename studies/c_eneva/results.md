# Eneva: does Brazil's grid operator's plant data forecast its thermal generation? (19 December 2026)

**Question.** Eneva, a Brazilian company that runs gas and coal power plants, reports how much electricity its thermal plants generated each quarter. Since late 2022 it does this in an operational release 14 to 19 days after the quarter ends; before that, in its results 5 to 12 weeks after. Brazil's grid operator, ONS (Operador Nacional do Sistema Eletrico), publishes every plant's hourly output as free open data the day after. Adding up Eneva's own plants should count what it reports.

**Short answer: build with caution, close to worth building.** It is the strongest result so far. The method fixed in advance beat every simple forecast in almost every quarter, by a huge margin. It is held at caution for the same reason as Adani Power: three of the last eight quarters were seen before the method was fixed. It also needs proof that the data looks the same on release day as it does now. These are forecasts of a reported figure, not investment advice.

| Fixed method: Eneva's plants in the ONS data x last quarter's ratio of reported to ONS (net basis) | Wins against the average of the last four quarters | Our average miss | Simple forecast's miss |
|---|---|---|---|
| All quarters, 2016 to 2026 | 36 of 37 | 2.3% | 53% |
| Outside 2020 to 2023 | 21 of 21 | 1.6% | 61% |
| Last 8 quarters | 8 of 8 | 2.4% | 55% |
| Last 8, only the 5 not seen before freezing | 5 of 5 | 2.1% | 51% |
| Gross basis instead of net (another reading of the fixed rule; reviewers' rerun) | 18 of 18 outside 2020 to 2023; 8 of 8 last 8 | 1.0%; 1.7% | 62% |

"Simple forecast" = a forecast from Eneva's own past figures only. Nine were scored, including two that know when plants were added. The method won at least 20 of 22 outside 2020 to 2023 and 6 of the last 8 against every one of them. The simple forecasts miss by half because thermal plants in Brazil run only when the grid operator calls on them, which depends on rain and reservoirs: Eneva's quarterly output has ranged from 32 to 5,577 GWh.

**Why it works.** ONS's figure is each plant's gross output. It matches Eneva's gross generation plant by plant almost exactly (ratio 1.00). Eneva's net figure runs about 6% lower (5% for gas plants, 11% for coal). So last quarter's ratio carries the net-to-gross gap and little else. What the method sees is how hard the grid ran Eneva's plants this quarter, which the simple forecasts cannot know.

**Checks.**
- *Lead.* ONS's files run about one day behind; this was observed once, on 17 and 18 December 2026. With the last 3 days of each quarter left out, the method still wins 20 of 20 outside 2020 to 2023 and 8 of 8; with 15 days left out, 18 of 20 and 8 of 8. So the forecast is ready 11 to 15 days before the operational release, and 4 to 11 weeks before the results in earlier years.
- *Noise.* Adding up to 20% random error to the quarterly ONS sums still meets every bar in 98% of trials.
- *Plant set.* Plants are matched by their official registration code, because ONS renamed every plant in May 2026. Each plant counts from the day Eneva's purchase closed or the plant first ran, and stops when Eneva stopped consolidating it: Pecem II from April 2026, Itaqui from September 2026. Applying the rule literally instead (Pecem II to its sale on 31 August, Itaqui never stopped) changes one quarter by 0.1 point.
- *Earlier disclosure.* None of the titles of Eneva's 709 material-fact notices and announcements gives generation before the operational release.

**Why only caution.**
- *Seen quarters.* The idea scout saw 2024Q1 to 2025Q1 and 2025Q3 before the method was fixed. On the 5 unseen quarters of the last 8 the method won 5 of 5, but the rules ask for a clean 8.
- *Data visible then.* Each monthly ONS file is rewritten until the end of the following month, so the last month of every quarter in this test is in a version written after Eneva's release. What the file showed on release day is unverified. The result survives a 40% error either way in the quarter's sum, but every revision passes into the miss one for one.
- *History.* ONS lists this dataset as created in May 2024. Whether the same hourly plant data could be downloaded within days in earlier years is unverified. Counting only quarters after that date leaves 10 outside 2020 to 2023, all won but under the 12 the rules need.
- *Live misses of 4 to 5% when plants change.* Eneva's first figures sometimes include output ONS does not show, or are restated later. Examples: Azulao I's test output in April to June 2026 (94 GWh), a Parnaiba II figure corrected after the release in late 2024, and plants bought in October to December 2024 counted from before the purchase closed. Such a miss also carries into the next quarter through the ratio. Live forecasts should be given as a range.
- *Market edge.* The data is public the day after, so this is an edge over waiting for Eneva's release, not necessarily over other market players.

**Review.** Three independent reviewers (future data, source figures, verdict against the rules) reproduced every number and all reached caution. Corrections made:
- 2017Q3 was first printed on 9 November 2017 in its own release, which reads with another text tool, not in March 2018. The first run is kept in `score_first_run.txt`; the corrected run, in `score_corrected_run.txt`, gives the numbers above (it was 35 of 36 and 20 of 20).
- The fixed rule's wording on net or gross was ambiguous; both readings are shown and both pass.

**Next step.** Around 2 to 5 January 2027, run `forecast_live.py 2026Q4` to save the October to December 2026 forecast before the operational release (about mid-January). The script keeps dated copies of the ONS files, so the rewrite at month end can be measured; copies of the October to December files as they stood on 18 December 2026 are already kept. Three clean quarters (operational releases of about January, April and July 2027) can move the verdict to worth building.

**Data.** ONS 'Geracao por usina em base horaria' (dados.ons.org.br, CC-BY; Operador Nacional do Sistema Eletrico credited; summed by plant and quarter, not otherwise changed), 2013 to November 2026. Eneva's results releases (2013 on) and operational releases (from 4Q22) from its investor site's file list. Figures were extracted twice, independently, and agreed to the digit. 2016Q4's complete net figure was first printed in August 2017 and is dated there.

**Files.** `frozen_choices.json`, `get_data.py`, `plants.py` -> `plants_daily.csv`, `ons_names_seen.csv`, `reported.csv` (each figure with its document and date), `score.py` -> `quarters.csv`, `scores.csv`, `score_first_run.txt`, `score_corrected_run.txt`, `checks.py` -> `checks_output.txt` (its 'gross basis' line used net dates; the reviewers' faithful gross rerun is in the table above), `forecast_live.py`.
