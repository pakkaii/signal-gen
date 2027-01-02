# British solar farm funds: half-year electricity output, from regional solar output or sunshine

Draft, not yet independently reviewed. Worked on 2 January 2027. **No forecast was made and nothing was scored.**

## Verdict: not testable (too few periods to judge)

The idea needs at least 12 dates outside 2020 to 2023. I can reach 6. The half-year reports from before 2020 are not in any place we may read by script. The test stopped at the count, as the rules ask. This says nothing about whether sunshine works as an early sign.

| Way of counting, outside 2020 to 2023 | Dates | Needed |
|---|---|---|
| **The rule fixed beforehand: one date per calendar half, the funds averaged** | **6** | 12 |
| Every separate month-end counted as its own date (too generous) | 11 | 12 |
| Fund by fund (not allowed to decide, because they share one sky) | 15 | |
| If every old half-year report could be read | 17 | 12 |

## The words

- **The funds:** Foresight Solar (FSFL), Bluefield Solar (BSIF) and NextEnergy Solar (NESF). They own solar farms and sell the power.
- **Figure wanted:** electricity made by their British farms in each half-year, in GWh (a GWh is a million kilowatt-hours).
- **Budget:** the output a fund planned for, in normal weather.
- **PV_Live:** Sheffield Solar's estimate of solar output in Britain, by region.

## Gate 1: when was the output first in print?

Not settled for any fund, and that alone would hold up a test.

- **Foresight:** the scout's note says its third-quarter update gives output against budget for the quarter and the nine months. Search results also show fourth-quarter updates, which come before the yearly report. Those are on the London exchange's site, which we may not use. So its first print for the second half cannot be dated or read. Unless that changes, Foresight drops out.
- **NextEnergy and Bluefield:** Quartr lists no quarterly asset-value updates for them. I cannot say whether those updates gave output.

## Gate 2: the count

1. **The list came first.** I counted from lists of documents, and committed the grouping rule and the count before reading any output figure.
2. **Quartr has no half-year report from before 2020 for any of the three.** The oldest paper for a first half is for December 2020 (Bluefield, slides only), September 2021 (NextEnergy) and June 2023 (Foresight). Before that it has yearly reports only.
3. **Do the old yearly reports print the two halves apart?** Mostly not.
   - NextEnergy's reports for the years to March 2016 and March 2017 give the first half, but only as a percentage of budget, and only for the farms it was already monitoring. The budget in GWh for the half is not beside it. From the 2018 report on, the table shows full years only.
   - Bluefield's tables for 2017 to 2020 are yearly. The part of its 2015 report that I read also gives only yearly percentages.
   - For Foresight, word searches found no half-year output.
   - Counting NextEnergy's percentages anyway would add 4 dates and give 10. Still too few.
4. **Yearly output was not put in its place.** That would be a different figure, and the rules say not to widen them to reach 12.

## Access

| Source | What its terms say | Result |
|---|---|---|
| Met Office | Content is under the Open Government Licence, but "you may not use any robot, spider" or other automated device to copy it | **No script downloads.** No sunshine file was fetched |
| Sheffield Solar PV_Live | CC BY 4.0, no ban on scripts | Open. It became the signal under test, for this reason alone. No value was fetched |
| NextEnergy's site | Forbids reading by "automated means" without written permission | Closed to us |
| Foresight Solar's site | Robots file allows all, but I found no terms linked from its home page | No downloads |
| Foresight Group's site (the manager) | Forbids collecting its information into a database | Closed to us |
| Bluefield's site | Now forwards to Drax, its new owner | Nothing to read |
| Quartr | Used for the funds' own past papers, 12 calls | |

**The scout's note needs a correction.** It called the Met Office files open. The licence is open, but the site's terms of use bar scripts. Any other idea that uses files from www.metoffice.gov.uk has the same problem.

## What would reopen it

- **The old half-year reports, 2014 to 2019.** NextEnergy or Foresight Solar could give written permission for their sites, or the owner could supply the papers by hand. Five or six calendar halves are needed beyond the 6, and a few more would be wise.
- **The old quarterly updates**, to settle gate 1.
- The Met Office's permission is not essential, because PV_Live is open.
- **Waiting does not help soon.** Bluefield has been delisted, and NextEnergy is for sale. Two dates a year would take until about the end of 2029.

## Seen beforehand

- **By the scout:** NextEnergy's output for two recent halves, and Foresight's result against budget for one recent quarter. The scout also opened one sunshine file and a few PV_Live hours.
- **By me, after the count was committed:** yearly and some first-half percentages against budget for NextEnergy (2014/15 to 2016/17), yearly yields for Bluefield (2014/15 to 2019/20), yearly output for Foresight (2016) and its result against budget for 2019.
- **Signal values:** none. Anyone who takes this up again must list these.

## Doubts

- I did not open every old yearly report page by page. I relied on word searches plus two reports read in part. A half-year figure inside a picture would be missed. Foresight's six old yearly reports are the main gap.
- The count of 6 assumes each recent report prints British output separately. I did not check. If some do not, the count is lower.

## Slips

1. Bluefield's address forwarded to drax.com, so one Drax page was fetched before I had read that site's robots file.
2. I opened NextEnergy's home page and terms page by script before I knew its terms forbid that. I sent nothing after reading them.
3. My committed gate file said to look "once" at the old yearly reports. It took four searches and two part-readings. None of them changed the count.
4. There is no separate commit for freeze, inputs and first score, because the test never got that far.

## Clock and files

Gate rules and count: commit `b46458a`, before any output figure was read. This page: the commit after it. `count_periods.py` and `out_count.txt` hold the count, `frozen_gate.json` the rules, `requests_log.csv` every request.

Forecasts of a reported figure, not investment advice.
