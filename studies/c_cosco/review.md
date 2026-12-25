# Independent review: COSCO SHIPPING Holdings (25 December 2026)

**Verdict I would record: worth building, with one win to spare.** My own code, reading the saved PDFs again, gives the same score. Its weak points are short leads before 2020 and little room for error.

Script: `review.py`.

## Rebuilt score (against "same as last quarter", the hardest simple forecast)

| Quarters | Won | Our miss | Rival's miss |
|---|---|---|---|
| **Counted (outside 2020 to 2023), rules as frozen** | **21 of 28** | **3.5%** | **10.3%** |
| Counted, with the amendment | 21 of 28 | 2.9% | 9.7% |
| Counted, Chinese rules throughout (my version) | 21 of 28 | 3.1% | 9.6% |
| Last 8 | 6 of 8 | 3.0% | 12.5% |
| 2015 to 2019 (amended) | 12 of 17 | 2.7% | 7.0% |
| 2024 on | 9 of 11 | 3.2% | 13.8% |
| All (amended) | 35 of 44 | 2.7% | 11.2% |

## 1. Order of work

- **Git shows:** rules and scorer (15:16:01), then inputs and amendment (15:17:30), then first score (15:17:32). `out_first.txt` has one commit and is unchanged.
- **File times agree.** `score.py` was last saved at 14:43, `revenue.csv` at 15:16:25, the amendment at 15:17:29. `out_first.txt` was created at 15:17:30, after the inputs commit.
- **They cannot prove that nobody looked first.** All four commits fall within 152 seconds. Readable text of every report was on disk by 15:15, before the freeze. The program that reads revenue was saved 23 seconds after the freeze, so it may be older. A score shown only on screen would leave no trace..
- **The amendment** fixes a real error, and the check that reveals it is built into `make_revenue.py`. But revenue was visible by then, so its effect on 2015Q1 could be seen by eye. It fixed 2014 and left 2016 (disclosed). Fixing both gives 3.1%, not 2.9%.
- **Headline:** use `out_first.txt` (3.5% against 10.3%), with the others beside it.

## 2. Figures

- All 53 parent quarters, 53 OOCL quarters and 27 shares match the PDFs, with dates and times.
- January to March and July to September follow Chinese rules. The other quarters mix Hong Kong totals with Chinese ones. The Shanghai yearly reports for 2015 to 2018 print all four under Chinese rules. Against them the study is 0.1% to 0.6% too low, except 2016: 1.7% (April to June) and 1.3% (October to December) too high.
- The three exclusions were fixed beforehand and do not help the result. With them back: 23 of 31, 3.4% against 9.8%.

## 3. Timing

- 2017Q3 had one trading day. 2015Q1, 2015Q3 and 2019Q3 had three each. If these four counted as lost: 17 of 28, which is "build with caution". The rules set no minimum lead, so I count them.
- Since mid-2021 the shortest lead is 10 days.
- 2016Q4: Shanghai published on 30 March 2017, so the lead is 62 days, not 63.
- OOIL's own results come later and change nothing.

## 4. How firm is it?

- One win fewer passes (20 of 28, 71%). Two fewer means caution (68%).
- 2015Q2, 2015Q3 and 2017Q3 were won by less than 0.7 points.
- **Forecasts 1% lower would win only 19 and fail the bar.** This is in the output files but not in `results.md`.
- 2015Q1 is 15% of our total miss. Without our three best: 18 of 25.

## 5. Adding up, or reading freight rates?

- Adding up alone cuts the miss from 11.1% to 7.9%. The full forecast reaches 2.7%, so most of the gain is a read of the rest of the group.
- That read is mostly price. OOCL's revenue per box alone gives 4.7%; its box count alone gives 8.4%.
- **A price rival was possible.** The parent's own saved papers print averages of the China Containerized Freight Index. I could build it for 8 counted quarters: it missed by 8.1%, ours by 2.9%. The verdict stands, but 20 quarters are untested.
- SITC, another Hong Kong-listed line, reported after OOIL in the recent quarters I checked.

## 6. Early disclosure

No early revenue found. I also opened the 89 general notices posted between OOIL's update and the day before results in counted quarters. None gives the quarter's revenue; two are mostly scanned images I could not search. Two alerts in 2017 give growth in boxes carried (about 54% and 34.72%), which `results.md` should mention.

## 7. Fixes needed

- **`periods.csv` and `periods_amended.csv` hold OOCL's revenue in yuan** (`oocl`, `oocl_prev`), although `results.md` says that table stays local because of HKEX's terms. Remove the columns, and settle the earlier commits before any push.
- "Won 13 of 16" without OOCL's part ignores the lead rule: 12 of 16.
- "28% to 33%" is for all years. The 16 counted quarters run from 28% to 31%.
- "Before any score" should read "the files show no earlier score".
- Add the 1% result, the score with exclusions back, and the price rival.
- Explain "first printing", "running totals" and "consolidated".

**Rules not fully met:** no price rival was scored (the study says so); the OOCL input was not committed, not even as a fingerprint.

I made 98 requests to HKEXnews through `net.py`; the log is local.
