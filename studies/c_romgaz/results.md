# Romgaz (Romania, natural gas): quarterly revenue from its own early notice

**Skip.** Tested and independently reviewed on 28 December 2026. The review ([review.md](review.md)) rebuilt all 15 forecasts and agrees with the word.

**Corrections, 28 December 2026 (review).** The tables below show the score as first run.

- **Wrong date for the 2018 yearly report.** Romgaz's own list of shareholder meetings, already saved here, shows it online by 25 March 2019, not 25 April. So the first forecast could use it. January to March 2019 becomes 1,599 (-6.7%) instead of 1,632 (-4.7%). Our average miss becomes 8.3% and 6.6%, not 8.2% and 6.4%. Quarters won stay at 8 of 15. On the 7 blind quarters ours becomes 11.1%, or 3.4% with the idle-plant repair.
- **The second line** (gas revenue only) then has 14 quarters, not 13. Ours missed by 4.6% against 9.1%, won 7 of 14 and 9 of 14, and grades as caution, not skip. It never changes the verdict.
- **The 2026 budget** went online about three hours after the notice of the same day. The rules count whole days, so it stays in. Taken out, the rival gets harder (5.6%) and we win 7 of 15.
- **The new gas price of 2024.** A Romgaz paper of 31 May 2024 already named the order that cut it, without the price.

## Verdict

**Skip.** Romgaz prints how much gas it sold and how much power it made 16 to 28 days before its results. Our formula built on those counts missed revenue by 8.2% on average. Its yearly budget, less what it had already reported, missed by 6.0%.

| 15 quarters | Share of the quarter itself | Share of the average quarter |
|---|---|---|
| Our average miss | 8.2% | 6.4% |
| Hardest forecast without the notice: the budget | 6.0% | 5.7% |
| Quarters won | 8 of 15 (53%) | 8 of 15 (53%) |
| Last 8: won | 4 | 4 |
| Last 8: our miss / the budget's miss | 4.0% / 4.5% | 4.4% / 5.0% |
| Typical (middle) miss, ours / the budget's | 4.7% / 6.1% | 4.6% / 3.8% |
| Verdict | skip | skip |

**One quarter decides it.** Without July to September 2019 the verdict would be caution. Even with both flaws below repaired it stays at caution: 10 of 15 won, and only 4 of the last 8. No version in this file reaches "worth building".

**What went wrong:**

- **An idle power plant (our own mistake).** From April to June 2019 the plant made almost no power, but still had some power income. Our formula turned that into a huge price per unit of power, and forecast the next quarter 56% too high. We saw this coming from the figures before scoring, wrote it down, and kept the verdict on the original formula.
- **A price cut we could not use in time.** The government cut the fixed gas price by 20% in April 2024. The first Romgaz paper we found with the new price came out on 14 August 2024, after the forecast day (25 July). We were 21% too high.
- **The budget is good.** From 2024 on, most of the gas went out at a price the government sets a year ahead. That probably makes revenue easier to plan (our guess, not tested). The cut budget of May 2024 also already held the lower gas price, which our formula did not know.

## The words

- **Revenue:** everything the Romgaz group billed in the quarter, as first reported, in Romanian lei.
- **The notice:** "Preliminary Key Operational Results". It gives gas sold, power made and gas stored. It gives no money.
- **Fixed price:** the government orders producers to sell part of their gas at a set price: 68 lei per megawatt-hour (a unit of energy) from May 2019, 150 from April 2022, 120 from April 2024, 110 from April 2026.
- **The budget forecast:** the group's yearly budget, less the quarters already reported, split over the quarters left in the usual pattern. A budget was in print for all 15 quarters. In May 2024 and September 2026 only the parent company's budget was changed, so we moved the group's budget by the same amount.
- **Blind quarter:** one whose revenue nobody in this project had seen when the rules were fixed.

## Our formula

1. **Gas:** last quarter's gas revenue × gas sold now ÷ gas sold last quarter, moved by any change of the fixed price on the share of gas sold at it.
2. **Power:** power made now × last quarter's revenue per unit of power.
3. **Everything else** (storage, services): as last quarter.

Only papers in print on the day of the notice were used. The rules, 15 quarters, rivals and scorer were fixed before the figures were collected ([frozen_choices.json](frozen_choices.json)).

## Quarter by quarter (million lei)

| Quarter | Notice | Days before results | Revenue | Ours | Miss | Budget | Miss | Blind |
|---|---|---|---|---|---|---|---|---|
| Jan-Mar 2019 | 17 Apr 2019 | 28 | 1,713 | 1,632 | -4.7% | 1,586 | -7.4% | yes |
| Apr-Jun 2019 | 22 Jul 2019 | 23 | 1,162 | 1,175 | +1.1% | 965 | -16.9% | yes |
| Jul-Sep 2019 | 22 Oct 2019 | 23 | 916 | 1,428 | +55.9% | 854 | -6.7% | yes |
| Oct-Dec 2019 | 28 Jan 2020 | 28 | 1,290 | 1,292 | +0.2% | 1,299 | +0.8% | yes |
| Jan-Mar 2024 | 26 Apr 2024 | 19 | 2,273 | 2,277 | +0.2% | 2,453 | +7.9% | |
| Apr-Jun 2024 | 25 Jul 2024 | 20 | 1,624 | 1,967 | +21.1% | 1,723 | +6.1% | |
| Jul-Sep 2024 | 28 Oct 2024 | 18 | 1,733 | 1,592 | -8.1% | 1,866 | +7.7% | yes |
| Oct-Dec 2024 | 3 Feb 2025 | 25 | 2,300 | 2,186 | -4.9% | 2,337 | +1.6% | yes |
| Jan-Mar 2025 | 29 Apr 2025 | 16 | 2,380 | 2,383 | +0.1% | 2,357 | -1.0% | |
| Apr-Jun 2025 | 29 Jul 2025 | 16 | 1,868 | 1,978 | +5.9% | 1,800 | -3.6% | |
| Jul-Sep 2025 | 28 Oct 2025 | 17 | 1,800 | 1,812 | +0.7% | 1,742 | -3.2% | |
| Oct-Dec 2025 | 4 Feb 2026 | 23 | 1,978 | 1,988 | +0.5% | 1,781 | -9.9% | yes |
| Jan-Mar 2026 | 28 Apr 2026 | 17 | 2,138 | 1,969 | -7.9% | 2,387 | +11.6% | |
| Apr-Jun 2026 | 27 Jul 2026 | 18 | 1,745 | 1,920 | +10.0% | 1,813 | +3.9% | |
| Jul-Sep 2026 | 27 Oct 2026 | 17 | 1,818 | 1,787 | -1.7% | 1,836 | +1.0% | |

2020 to 2023 were left out by the rules: the pandemic and the energy crisis.

## Blind and seen quarters

An earlier search in this project had already seen the revenue of 8 of the 15 quarters. The other 7 are the honest part, though too few for a grade of their own.

| Share of the quarter itself | Ours | Budget | Won |
|---|---|---|---|
| 7 blind quarters | 10.8% | 7.3% | 4 of 7 |
| 7 blind quarters, idle-plant flaw repaired | 3.1% | 7.3% | 5 of 7 |
| 8 seen quarters | 5.9% | 4.8% | 4 of 8 |

Six of the last 8 had been seen. Against the forecast that was hardest on the blind quarters alone (half budget, half year-ago quarter; 7.0%), ours won 5 of 7, or 6 of 7 with the flaw repaired.

## Do our extra steps help? (grade B)

**Also skip.** The plainest use of the notice, last quarter's revenue × gas sold now ÷ gas sold last quarter, missed by 5.2% (5.0% of the average quarter). Ours missed by 8.2% (6.4%) and won 8 of 15.

That plain form also beat the budget slightly: 5.2% against 6.0%, 8 of 15 won. It would grade as caution. We picked it out after seeing the score, so it does not count.

## Checks (none changes the verdict)

| Version | Our miss | Budget | Won | Last 8 | Would grade as |
|---|---|---|---|---|---|
| Original formula | 8.2% | 6.0% | 8 | 4 | skip |
| Idle-plant flaw repaired | 4.6% | 6.0% | 9 | 4 | caution |
| Fixed prices known from the day they applied | 6.6% | 6.0% | 9 | 4 | skip |
| Both | 3.0% | 6.0% | 10 | 4 | caution |
| Other way to read the 2026 price gap | 8.9% | 6.0% | 8 | 4 | skip |

- These versions were written down before the score, but after the figures had been typed in ([frozen_amendment.json](frozen_amendment.json)).
- With only the idle-plant repair, leaving out any one of four quarters gives skip again. With both repairs, leaving one out never changes the grade.
- **Second line, gas revenue only (13 quarters):** ours missed by 4.5%, the hardest rival without the notice by 9.3%. But ours won only 6 of 13 on one measure and 8 of 13 on the other, so it is skip too (corrected at the top: 14 quarters, caution). The budget is not among these rivals.

## Slips

- **Waiting time.** We downloaded the first notice 22 seconds after fixing the rules and the first results report three and a half minutes after. The figures were locked 15 minutes after the rules, and the score came 10 minutes after that. No rule changed in between.
- **The 2026 price gap.** Our rules did not say what to do when an order is in print but its price is not. We carried on the last printed price (120 lei).
- **The cheap check on 2018** used first prints. Romgaz later moved some revenue between lines. With the moved figures the price per unit changed about 4% a quarter instead of 9%. We went on either way.
- **A page we could not use.** Romania's official law site bars Claude by name in its robots file. We opened only that file, so prices count from the day Romgaz printed them.

## Doubts

- Fifteen quarters is few, and they come from two different price periods.
- The notices changed. In 2019 they gave Romgaz's own gas in terawatt-hours. Now they give domestic gas including bought gas, in cubic metres.
- The day the 2018 yearly report came out was set wrong; see the corrections at the top.
- Two reports (November 2024 and February 2025) seem to print no share of gas sold at the fixed price, so an older share stayed in use.
- The fixed price is due to end in March 2027, and gas from the Black Sea field Neptun Deep is planned for 2027 (from outside general knowledge, unverified). Either could break the pattern.

## Next

October to December 2026: the notice is expected in early February 2027 and the results around 26 February 2027 (both unverified, going by last year). No live forecast is planned. If Romgaz is ever tried again, use the plain form with new rules, and count new quarters only.

## Times (computer clock, 28 December 2026, UTC+8)

| Step | Time | Commit |
|---|---|---|
| Rule for the cheap check | 14:03 | bde1987 |
| Cheap check done | 14:07 | 3136b9e |
| Rules, rivals and scorer fixed | 14:11:45 | f710377 |
| Figures, notes and planned repairs locked | 14:26:41 | d0fa7aa |
| Scored once, output unchanged | 14:37:06 | 78817de |

## Sources and permission

- **Romgaz** (www.romgaz.ro): notices, reports, yearly reports and budget papers, 10 seconds apart, none refused. Its robots file allows these pages. Its legal notice says the "trademark and logo" may not be copied without permission, and we use neither. It does not mention scripts.
- **World Bank** gas prices and **European Central Bank** exchange rates, already in this project. Used for rivals only.
- The Bucharest exchange was not asked for anything. Quartr was not used.
- Files: [inputs_notes.json](inputs_notes.json), [out_first.txt](out_first.txt), [checks_out.txt](checks_out.txt), [fingerprints.json](fingerprints.json) (fingerprints of all files at the time of the inputs).

Forecasts of a reported figure, not investment advice.
