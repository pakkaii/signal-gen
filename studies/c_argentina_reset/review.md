# Independent review: CCU and Argentina's rewritten year (26 December 2026)

**Verdict agreed: skip.** Both scores rebuild. The 2018 correction is right as a matter of fact, but the written rules let the frozen formula decide, and the corrected version would not hold up well anyway.

Code: `review.py`; output: `out_review.txt`.

## What matches

| Check | Result |
|---|---|
| Both scores, own code from the raw price and peso files | largest gap 0.25 million pesos in any quarter or version |
| Frozen formula, 16 counted quarters | 29.61% against 22.21% for year ago, 6 won |
| Corrected formula | 16.31% against 18.88% for careful arithmetic, 9 won |
| Segment sales of all 16 counted quarters | found in that quarter's own release |
| Argentina's year to date | found in the accounts for 36 of 39 quarters; the other three (2022) come from the next year's comparison column |
| Price index release dates | 15 of 15 match INDEC's calendars; always 21 days or more before CCU's report |
| Closing peso rates | within 1% of the rate CCU prints, every counted quarter |
| Frozen file and `score.py` after the freeze | unchanged; first counted release fetched 04:00, after the 03:59 commit |

Not checked: whether INDEC ever changed an index value after first printing. We hold today's series and only one original bulletin.

## Which version decides

- **`frozen_choices.json` does not say what happens to a correction.** `frozen_amendment.json` does: the frozen formula "is scored first and decides". TEST_BRIEF_R4 asks for both scores to be shown. DEEP_TEST_PROTOCOL has no rule on corrections of fact made before scoring; its nearest one treats a substitute chosen afterwards as a side check. The reviewer's brief says later variants "can never improve a verdict". So: **skip.**
- **The correction is true.** CCU's release for the fourth quarter of 2018 prints the segment with and without the rule. The effect was +22,668 for the quarter and -15,430 for July to September. Rewriting only from July gives +24,195 and -17,484. Rewriting the whole year would give +81,071 and -98,782.
- **It could have been chosen with the outcome in view.** Every counted release had been downloaded and turned into text by 04:06. The amendment and its script were saved at 04:08:55, and committed at 04:15:24 together with the figures, four seconds before the first score. No score is known to have been run earlier, and the correction has no fitted number, but the files cannot prove the order of knowledge.

## The harder rival

The project's rule is to compare on quarters where every forecast exists. The scorer did not, and so passed over the average of two years.

| 15 common quarters | Formula | Average of two years | Careful arithmetic | Reads |
|---|---|---|---|---|
| Frozen | 27.3% | **20.6%**, 6 won | 30.1% | skip |
| Corrected | 17.1% | 20.6%, 8 won | **19.5%**, 8 won | caution |

**One rival nobody named:** careful arithmetic with no growth guess and no rewriting (year-ago own sales in constant money at this quarter's average level). It misses by 17.6% and beats the corrected formula in 9 of 16 quarters. Against it the corrected version is only 7% better: skip. I thought of it after the scores were known, so it is a warning, not a ruling. The mean of the last four quarters misses by 32.0% and changes nothing.

## How fragile the corrected version is

- **Four quarters each turn it to skip when removed:** Q3 2019, Q4 2019, Q4 2024, Q3 2026. The write-up said one.
- **By shock:** without the August 2019 slump it is worse than careful arithmetic (17.4% against 16.6%, 7 of 14). It is closer in 4 of 6 shocks.
- The frozen version stays skip whichever quarter is removed.

## Is CCU the only firm?

- **CCU:** yes, in all counted quarters where the note prints a quarter, it equals new year to date less old. In the second and third quarters of 2021 (not counted) the Argentine line is off by 3,007 and 8,246.
- **Coca-Cola Andina:** confirmed for July to September 2022 in both reports. The quarter is its own sales.
- **Cencosud: the claim was wrong.** Its annex prints sales on the reported basis, and there the quarter is new less old: 10,279,796 - 6,390,271 = 3,889,525, printed 3,889,526. The inflation effect behaves the same way (108,071). Both are group figures; its accounts were not opened for Argentina's line. A second test may be possible. It does not change CCU's result.
- **Start date:** July 2018, confirmed in the September 2018 accounts and by the arithmetic above.

## Licences

- **Price feed: confirmed now, not then.** datos.gob.ar still answers with an error (502), robots file included. The feed's own terms page (datosgobar.github.io/series-tiempo-ar-api/terms/) leaves the licence to each publisher and sets only request limits. The feed's description of this series says "Creative Commons Attribution 4.0". I read both through a page-reading tool, not as raw files. INDEC's page links the ShareAlike version, so credit INDEC and keep the same licence to be safe.
- **Rule broken:** the prices were downloaded 15 seconds after the terms page failed, before any licence was read.
- **Coca-Cola Andina's site:** nothing from it is in git, only its addresses in the request log. The figures quoted come from Quartr. Three saved pages remain in the local, ignored `data/terms/`; I would delete them.
- `signals.csv` holds INDEC index values and central bank rates for quarter ends, not only "derived totals" as its script says. Both sources allow this with credit.

## Mistakes fixed in results.md

Hardest rival named in the first line; "one quarter" changed to four; Cencosud; "not hindsight" withdrawn; licence and the broken rule stated; amendment A2 does touch one counted quarter (Q1 2024, through other countries' growth). Frozen files and `out_first.txt` were not touched.

## What I would record

**Skip.** Side note: the accounting rule is real and predictable, and the corrected formula reads caution on its numbers, but it was corrected with the counted reports already open and falls to skip without any one of four quarters. Score it as fixed today on new quarters, starting with October to December 2026 (rebuilt: 308,909 million pesos on assumed prices).
