# Review of the Enanta royalty test (26 December 2026)

**I agree: worth building.** The signal passes, our formula does not earn its extra steps, and little is left for an investor. All three belong in the first lines of `results.md`; I have put them there.

| Grade | Against | Our miss | Rival's miss | Won | Last 8 | Result |
|---|---|---|---|---|---|---|
| **A, the signal (this is the verdict)** | A9, hardest rival named beforehand | 2.47% | 10.73% | 14 of 16 | 7 | **worth building** |
| A, with the hardest rival I could build | R21, below | 2.47% | 7.99% | 14 of 16 | 7 | worth building |
| **B, our extra steps** | sales x the rate paid a year ago | 2.47% | 5.16% | 6 of 16 | 0 | **skip** |

## 1. What the verdict rule says

- **Rule:** point 19 of `TEST_BRIEF_R6.md` and the owner's decision in `recheck_passes/RULES.md`. A verdict is the fixed main formula against the hardest forecast that does not use the signal. Losing to a shorter form "does not lower the verdict".
- **Precedents:** Boeing (grade A 26 of 31, grade B skip) and Meridian (11 of 14, caution) both stayed "worth building". Enanta is the same case. TVS Motor also stands on its count.
- **Wording:** the draft hid the grade B "skip" halfway down. It should stand beside the verdict.
- **Which version to use live:** the rule asks for the simplest one that works. "Sales x year-ago rate" missed by only 0.4% in the last 8, but 5.7% over all 31 quarters. It fails when the year's sales pass a step at a different point than a year earlier, as in July to September 2024 (5.8% too high). The contract sum less the discount (S2, named beforehand) missed by 0.8% over all 31. Use S2. It cannot raise the verdict and does not need to.

## 2. A harder rival without AbbVie's new sales

I built 23 more (R1 to R23 in `review.py`), all after seeing the scores. Every one is in `out_review.txt`. Each works from the sales implied by Enanta's own past royalties and runs them through the steps and the January reset.

| Rival | Miss | We won | Last 8 |
|---|---|---|---|
| **R21: AbbVie's yearly outlook where it gave one; otherwise half "last quarter x usual season", half the average of the last four** | **7.99%** | **14 of 16** | **7** |
| R20: the same without the outlook | 8.82% | 14 | 7 |
| R16: outlook, otherwise half last quarter, half the average of four | 8.68% | 14 | 6 |
| R2: last quarter x usual season (three years, from 2018) | 9.76% | **12** | 7 |
| R10: average of four x growth trend | 11.11% | 12 | 5 |

- **No rival lowers the verdict.** R2 and R10 come closest: with one win flipped they would give caution. The bar uses the rival with the smallest miss, and that is not either of them.
- **They are favoured a little:** the outlook versions already take off the 2% discount, which nobody had printed in 2018.
- **The tester's season was distorted** by the launch of 2017. That is why its seasonal rival (A12) looked weak at 18.4%.
- **AbbVie's outlook:** one more search of its calls and slides since January 2024 found no number for this drug.
- **Enanta's own remarks:** one search of its calls found cost and cash guidance, none for the royalty.

## 3. How fragile it is

- **One win flipped:** still worth building, against A9 (13, last 8 6) and R21 (13, 6).
- **Each quarter removed, and every pair removed:** still worth building against R21; each quarter alone against A9 too.
- **2024 on only:** 9 of 11 against R21. Too few to judge alone.
- **July to September 2018 out:** 13 of 15. This one should be read with care, see 4.
- **Ties:** none against any rival.

## 4. Timing

**AbbVie came first in all 16 counted quarters, by 5 to 26 days** (12 in the middle). I read AbbVie's date from the first line of each saved release, not from the calendar, and Enanta's from the filing time of its results notice. All 33 agree with the tester's. Enanta files after the US market closes; the shortest lead was 4 to 9 February 2026.

**The two left-out quarters were fixed beforehand.**
- **October to December 2019** is named in the first frozen file. It is the only one that could have counted.
- **October to December 2022** is not named, but the scorer committed at the same time drops any quarter where AbbVie is not at least a day earlier. It lies in 2020 to 2023, so it could never count.

**One gap remains.** For 2 November 2018 I could prove that the 50% share and the January reset were in print ([annual report of December 2017](https://web.quartr.com/m/sources/s76074581080)), but not the step rates. The first table opened is in the report of 29 November 2018. Without that quarter the verdict is the same.

## 5. Slips in the process

None touches the result.

- **"No reduction is printed" is wrong.** Enanta spoke of a discount of about 2% in February 2023. The error hurt our own formula: it ran too high in 14 of 16 quarters.
- **The rival added after the freeze (A21)** differs from A17 in one quarter only and is not the hardest. It could only have made the test stricter.
- **Commits minutes apart:** rules 14:35:57, first download of a figure 14:36:26, inputs 14:43:38, score 14:44:51 (UTC). Git cannot prove that nothing was seen earlier. It matters little: the formula is the printed contract, with nothing to tune.

## 6. What it is worth to an investor

- **Share of revenue: all of it.** Enanta says total revenue "consisted of royalty revenue" from this drug. That bar is met.
- **The sums are small.** Last quarter: $12.9m of revenue against a $23.7m loss and $194.5m of cash and securities. Enanta keeps 45.5% of the cash until June 2032, or until the pension fund has had 1.42 times its $200m.
- **What our sum adds:** the royalty moved 15.5% from quarter to quarter on average. AbbVie's release removes most of that doubt for everyone at once.
- **What remains:** the date, and the small correction for the discount and the steps. This is a good check on a printed number, not a likely source of profit. Nobody has compared it with analysts' forecasts.

## What I rebuilt

- **`review.py`** is my own script. It reads the sales from the tables of the 33 saved releases (US plus international equals the total in each) and the royalty from the SEC facts file. **No figure or date differs.** The tester's scorer and checks also reran to the same output.
- **Opened on Quartr:** releases of [November 2026](https://web.quartr.com/m/sources/s82526947975), [November 2024](https://web.quartr.com/m/sources/s77995413300) and [February 2026](https://web.quartr.com/m/sources/s64580829292), and the [quarterly table for 2018 and 2019](https://web.quartr.com/m/sources/s58745780523). They confirm 10 of the 16 counted royalties, three of them to the nearest $0.1m, and three release dates. The other six rest on the SEC file alone.

## Corrected in results.md

1. Grade B, the reviewer's stronger rival and the small value to an investor now stand at the top.
2. "We assume each release came out on the day of the call": every release prints that date.
3. "6 of 16" against the year-ago rate includes quarters without a printed year-ago figure. On the 12 with one, our formula won 2.
4. What is and is not proven about the step table in November 2018.

**Slips of mine:** seven times a Quartr call went out in the same message as a local script. 14 Quartr calls, none refused, no web fetches.
