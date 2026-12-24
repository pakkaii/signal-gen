# Hydro One: transmission revenue from Ontario's peak electricity demand (24 December 2026)

Checked by one independent reviewer, who rebuilt every forecast with separate code and agreed with the verdict ([review.md](review.md)). Sentences they found wrong are corrected here.

**Question.** Hydro One owns most of Ontario's high-voltage lines. It is paid an approved rate for each month's peak demand. Both the rate and the hourly demand are public. Do they give the quarter's transmission revenue before the results?

**Short answer: caution, not worth building as it stands.** The forecast won **14 of 23** quarters (61%) outside 2020 to 2023. A pass needs 17.

| | Won | Our miss | Hardest simple forecast's miss |
|---|---|---|---|
| **Outside 2020 to 2023** | **14 of 23** | **4.1%** | **5.7%** |
| 2017 to 2019 | 8 of 12 | 4.8% | 7.1% |
| 2024 on | 6 of 11 | 3.4% | 4.2% |
| Last 8 | 5 of 8 | 3.9% | 5.0% |
| 2020 to 2023 (not counted) | 10 of 16 | 4.1% | 5.4% |

- **The hardest simple forecast** is "same quarter last year x the public change in approved rates". It was the hardest of the five both before the last 8 and over all 23 quarters.
- **The link is real.** Our misses are smaller on average, and revenue does move with the peak.
- **It does not win often enough.** A coin would win 14 or more of 23 about one time in five.
- **Lead:** about 38 days, shortest 31. This assumes the demand file was as quick in past years as it is today.

Forecasts of a reported figure, not investment advice.

## The method

Fixed in `frozen_choices.json` before the demand files or any revenue table was opened. Nothing is fitted.

- **Figure:** the "Transmission" line under "Revenues", as first printed. The "net of purchased power" version of this line is identical, so the definition is safe.
- **Peak:** the highest hour of Ontario demand in each month.
- **Rate:** the Hydro One group's approved yearly revenue divided by the yearly peaks of all Ontario transmitters, from the Ontario Energy Board's orders. A rate is used only from the day it was public, with one unproved case: a C$10.6m refund in the 2018 rate is used from December 2017, but the only copy we hold that prints it is from October 2018. Using it only from then changes no win (4.2% against 5.8%).
- **Forecast:** same quarter last year x the change in (rate x peak), three days after the quarter ends.
- **Back-dated revenue:** amounts belonging to earlier quarters are taken out of last year's figure if the company printed them. This applied once, to 2017Q3. The company printed one total, C$55m for three quarters. We split it by quarter ourselves, after reading the figures. The split wins one quarter, 2018Q3; without it the score is 13 of 23, still caution.

**Checks before scoring.** Revenue adds up to the printed year in all 11 years, 2015 to 2025. Our average monthly peak equals the one Hydro One prints in 43 of 45 quarters, and is within 3 MW in the other two. So later revisions of the demand files do not matter against the company's own figure.

## Where it goes wrong

| Quarter | Our miss | Why |
|---|---|---|
| **2025Q4** | 17% too high | Revenue was set aside to share extra profit with customers. The company books this in the fourth quarter. |
| **2017Q3** | 12% too low | A late decision added about C$55m, part of it for January to June. The Board had not printed the amount by the forecast date. |
| 2018Q1, 2018Q2 | 9% and 6% too low | Last year's figures had been booked at the old, lower rates. |
| 2020Q2 (not counted) | 12% too low | The same kind of back-dated decision. |

**The remaining problem is accounting, not demand.** Rate decisions, profit sharing and tax adjustments move revenue by as much as the weather does, and the peak cannot show them.

## How fragile is it?

| Test | Won, of the 23 unless shown | Our miss / rival's | Last 8 |
|---|---|---|---|
| One win flipped | 13 (57%), still caution | | |
| Without 2017Q3 and 2018Q3 | 13 of 21 | 3.8% / 5.8% | |
| Without the two quarters whose figures we had seen | 13 of 21 | 4.3% / 6.0% | 4 of 6 |
| Without fourth quarters | 12 of 18 | 3.7% / 5.9% | |
| Last 3 days of the quarter left out | 13 | 4.2% / 5.7% | 4 of 8 |
| Last 10 days left out | 13 | 4.3% / 5.7% | 4 of 8 |
| Last 31 days left out | 15 | 4.4% / 5.7% | 4 of 8 |
| 2017 catch-up also moved to the quarters it belongs to (added later) | 14 | 3.6% / 5.3% | 5 of 8 |
| Without 2025Q4 (chosen after the score) | 14 of 22 | 3.5% / 5.5% | 5 of 7 |
| Without our three best quarters (chosen after the score) | 11 of 20 | 4.2% / 4.8% | |

- **One win is a hair's breadth:** 2018Q1, C$385.1m against C$384.7m, both far from the actual C$421m.
- **The verdict stays "caution" in every pre-set test.** None reaches 70%. Two fewer wins would still be caution; three fewer would be skip.
- **The added rival decides the wins.** Against the four usual simple forecasts we win 16 of 23, one short of a pass. The fifth, with the public rate change, was fixed beforehand and is fair.
- **Three quarters carry much of the gain:** 2019Q2, 2019Q3 and 2025Q1.

## Side forms (fixed beforehand, not the verdict)

| Form | Outside 2020 to 2023 | Miss | Last 8 | Miss in the last 8 |
|---|---|---|---|---|
| Main form | 14 of 23 | 4.1% | 5 of 8 | 3.9% |
| **Peak counts half** | **17 of 23 (74%)** | 4.7% | 6 of 8 | 4.3% |
| Average of the last four quarters | 16 of 23 | 4.2% | 4 of 8 | 6.6% |
| No rate orders | 11 of 23 | 5.5% | 5 of 8 | 4.4% |

**"Peak counts half" would pass, but only just, and it was not the form we chose.** One fewer win and it fails. It also sits halfway to its rival, so it wins often by small amounts: its average miss is larger than the main form's. The honest use is to watch it on new quarters, not to switch now.

**Plain rivals with the same peaks (thought of after the score).** "Last year x change in peak", with no rates, misses by 5.2%; our form beats it in 15 of 23. Correcting last year for unusual weather, using nothing from the new quarter, misses by 5.3%; ours beats it in 14 of 23. So the rates and the new quarter's peak both add something, but not much.

## Did anything give the figure away earlier?

- **No forecast of quarterly transmission revenue was found** in the releases read or in a search of call transcripts. The company guides on yearly earnings per share and investment. The search was not exhaustive.
- **The approved yearly revenue is the nearest thing to guidance.** It is already inside the fifth simple forecast.
- **Everyone can see the same peaks.** Whether analysts already use them was not checked.

## Weak points

- **The lead is assumed, not measured.** The demand file is now rewritten daily. What it held three days after past quarters is not kept.
- **Only 23 quarters count.** The 2015 rate order could not be reached, so scoring starts in 2017.
- **Not fully blind.** Before the formula was fixed we knew 2025Q3, 2026Q3, 2016Q3, the 2024 and 2025 totals and the C$55m catch-up. All figures had been read before the amendment was written. While typing them in the writer also worked out in the head that 2018Q1 would come out too low. The main formula was not changed.
- **Peak demand is a stand-in.** Part of the charge follows customers' own peaks, and the line includes export and other income.
- **No copy is held of the pages for 2017Q2 to 2018Q4 revenue.** They were read online on Quartr, so the reviewer could not check them. They cover 7 scored quarters and 5 of the 14 wins.
- **2017Q2 and 2017Q3 revenue** come from the next year's reports, because the company's own files are gone from its site. Earlier restatement is unlikely (the year adds up) but unverified. The exact 2016Q3 results day is also unverified and changes nothing.
- **2018Q4 was later cut from C$410m to C$342m** after a tax ruling. We use the first print.
- **A slip in `frozen_amendment.json`:** it says every rate number came out before the previous results or after the forecast date. The June 2019 one came in between, but took effect inside the quarter being forecast (May), so no result changes.

## If it is ever revisited

Watch the main form and "peak counts half" side by side on new quarters. Leave fourth quarters out, or treat them as unknown, because of profit sharing. Check for a pending rate decision before each forecast.

## Sources and access

- **Demand:** Ontario's grid operator, reports-public.ieso.ca. Copyright © 2004-2026 Independent Electricity System Operator, all rights reserved. This information is subject to the Terms of Use set out in the IESO's website.
- **Revenue, dates and rate orders:** hydroone.com. Its terms allow one copy for personal, non-commercial use, so documents and input tables stay on this computer; `inputs_sha256.txt` holds their fingerprints. Scored revenue does appear in the score files.
- **Gaps filled from company documents on Quartr:** [2017 year](https://web.quartr.com/m/sources/s59710684310), [2018Q1](https://web.quartr.com/m/sources/s63673538797), [2018Q2](https://web.quartr.com/m/sources/s61408872035), [2018Q3](https://web.quartr.com/m/sources/s66213474179), [2018Q4](https://web.quartr.com/m/sources/s65697936554), [2019Q1](https://web.quartr.com/m/sources/s74711063499), [2019Q2](https://web.quartr.com/m/sources/s44593053748), [2019Q3](https://web.quartr.com/m/sources/s65658641790). Profit sharing booked in the fourth quarter: [2025Q4 call](https://web.quartr.com/m/sources/s253162414677672187194). The C$55m: call of 10 November 2017, company site.
- **Not reached:** the Ontario Energy Board's sites (oeb.ca, rds.oeb.ca) timed out on every try. No site refused us. newswire.ca was not used because its terms page was missing.

**Files:** `out_first.txt` (the only scoring of the main form), `out_restatebases.txt` and `out_dropdays*.txt` (tests), `out_extra.txt` (added after the score), `score.py`, `extra.py`.

Forecasts of a reported figure, not investment advice.
