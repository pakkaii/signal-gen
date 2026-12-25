# Humana: quarterly premiums from Medicare's monthly member files (25 December 2026)

**Question.** Every month Medicare's agency (CMS) publishes how many members each insurance plan has. Do Humana's members give its quarterly premiums before the results?

**Verdict: build with caution, and we would not build it as it stands.** One independent reviewer rebuilt the score and agreed on the figures ([review.md](review.md)). Outside 2020 to 2023 the average miss was **1.50%**, against **2.13%** for the hardest simple forecast. It won **13 of 18** (72%; a pass needs 13) and 6 of the last 8. That is exactly the bar for a pass, but one of the 13 was won by 0.004 of a point, or half a million dollars out of 13.7 billion. Our rule holds a pass that hangs on one quarter at caution.

| Quarters | Our miss | "Year ago x latest growth" | Won | Company guidance | Won |
|---|---|---|---|---|---|
| **Outside 2020 to 2023** | **1.50%** | **2.13%** | **13 of 18** | 3.82% | 14 of 18 |
| 2018 to 2019 (from April 2018) | 0.94% | 1.69% | 6 of 7 | 2.11% | 5 of 7 |
| 2024 on | 1.86% | 2.41% | 7 of 11 | 4.91% | 9 of 11 |
| **Last 8** (2024Q4 to 2026Q3) | **1.75%** | **2.33%** | **6 of 8** | 4.31% | 6 of 8 |
| January to March only | 4.16% | 6.17% | 4 of 4 | **2.24%** | **1 of 4** |
| April to December only | 0.74% | 0.98% | 9 of 14 | 4.27% | 13 of 14 |
| 2020 to 2023 (13 quarters, not counted) | 2.87% | 2.56% | 3 of 13 | 2.57% | 5 of 13 |

Against the others: last quarter 9 of 18 (its miss 3.31%), year ago 18 of 18 (11.15%), last quarter plus last change 14 of 18 (6.26%).

Forecasts of a reported figure, not investment advice.

## The main doubt

**The member files add little that simple forecasts do not already give.**

- **April to December:** premiums hardly move (0.64% on average). "Same as last quarter" misses by 0.64%; we miss by 0.74% and win only 5 of 14. We were too high in 11 of the 14 and got the direction of change right in 5.
- **January to March:** the yearly jump matters, and Humana's own guidance is better, 2.24% against our 4.16%.
- **Together:** "last quarter, but guidance in January to March" misses by 0.99% and beats us in 12 of 18. We looked at this mix after the score, so it is not the official rival.
- **The count is fragile.** January to March 2018 was set apart beforehand for lack of guidance, which we then found. The reviewer thinks our own rule should have counted it. Adding that quarter, a loss, gives 13 of 19 (68%), also "build with caution". All quarters from 2017 on, outside 2020 to 2023, give 15 of 23 (65%).

**Why January goes wrong:** the member count is right, the price is not. CMS's yearly change is a national average. Humana's premium per individual member rose about 12% in January 2024 against 5% to 6% in our forecast. In January to March 2026 we were 9.1% too high: we expected 4.0 billion dollars from stand-alone drug plans and Humana printed 2.6 billion.

## The method

Fixed in `frozen_choices.json` before any reported figure was put in a table. Nothing is fitted.

**Forecast = sum over individual, group and drug plans of last quarter's premiums x growth in average members, plus all other premiums held.** In January to March the premium per member also moves by CMS's announced yearly change, plus the change in the drug subsidy; drug plans move with the national average drug bid.

| Version, all fixed beforehand | Miss | Won |
|---|---|---|
| **Main form** | **1.50%** | **13 of 18** |
| No drug money in January | 1.91% | 11 of 18 |
| January step = Humana's own step a year before | 1.89% | 11 of 18 |
| Total premiums x growth in Medicare Advantage members | 2.12% | 10 of 18 |
| Check: main form with members frozen | 2.07% | 12 of 18 |

**One unusual quarter.** Dropping any one leaves 12 or 13 of 17, with our miss 63% to 75% of the rival's. Without January to March 2026: 12 of 17, 1.06% against 1.67%. Without January to March 2025: 12 of 17, 1.53% against 2.12%.

## Timing

One row per quarter in [timing.csv](timing.csv).

| Quarter | Last member file | Results | Lead in days, counted quarters (middle) |
|---|---|---|---|
| January to March | about 13 March | 24 April to 1 May | 42 to 48 (47) |
| April to June | 11 to 15 June | 29 July to 1 August | 46 to 50 (48) |
| July to September | 10 to 15 September | 30 October to 7 November | 48 to 56 (53) |
| October to December | 11 to 15 December | 5 to 11 February | 52 to 62 (57) |

- **Proof:** 11 of the 18 have the server's date on the file. **The seven in 2018 and 2019 rest on CMS's timetable** ("by the 15th of each month") and the table date inside the file, which is earlier in all seven. Even three weeks' delay would leave a lead.
- **Early news:** no results filing fell between forecast and results in a counted quarter. Other notices exist, but we could not read them: sec.gov documents are barred.

## Figures, gaps and what was seen

- **Premiums** are the consolidated line as first printed. All 36 quarters with a product table agree with the SEC's company data. Some product splits come from the next year's comparison column, as `products.csv` notes.
- **Members** match Humana's own year-end count of individual members within 0.2% (2016, 2017 and 2021). Drug-plan counts are 4% to 8% below Humana's own from September 2024 to 2026; we do not know why. Plans with 10 or fewer members are hidden and count as zero. One Humana-named plan sat under another parent in October to December 2014, which changes no score.
- **Guidance for 2024** is only January's 113 billion dollars. Later updates are not on Quartr, so guidance looks worse than it should in 2024.
- **2015 and 2016** have no readable product split, so the main form starts in 2017.
- **Seen before the rules were fixed:** premiums for October to December 2020 and 2021 (not counted), some 2018 and 2019 segment guidance, and member counts from October 2025 to December 2026. The last fall inside counted quarters: without 2025Q4 to 2026Q3 it is 10 of 14 (71%), 1.15% against 1.75%.
- **Clarifications** in `frozen_amendment.json` were made before the first score. No rule changed after it; `out_first.txt` is unchanged. `members.py` was also edited after the rules were fixed, to skip a duplicate file.

## Sources

Members, yearly payment change and drug bids: cms.gov. Its robots.txt allows the pages and files used, and we found no terms against copying. Results dates and totals: data.sec.gov. Humana's documents: Quartr, which refused a burst of nine requests; we carried on with fewer at a time. We did not confirm whether a refused request was repeated, which our own rule forbids.
