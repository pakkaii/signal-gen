# Independent review: Meridian Energy, half-year energy margin (26 December 2026)

**Verdict agreed: worth building, with two provisos.** Every number reproduces and no later data was used.

1. The pass belongs to the monthly table, not the formula: the plain sum of the table does about as well.
2. The regulator's weekly margin, public since July 2024, was never tried as a rival. If it beat us in two of the last three halves, the verdict would be caution.

Code: `review.py`; output: `out_review.txt`.

## What matches

| Check | Result |
|---|---|
| Forecasts and rivals, own code | 254 of 254, no gap |
| `score.py` run again elsewhere | same output, same `periods.csv` |
| Monthly table against the page images, by eye | 686 of 686 cells |
| Report dates | 24 of 24 |
| Margins on the cited results page | 24 of 24, New Zealand line, first print |
| January to June = year less first half | all |
| Anything used before it was printed | none |
| Rules, scorer, inputs changed after commit | none |

## Early disclosure: 14 is the right count

- **No project rule I found says "from then on"**; the tester takes it from the task. The protocol says a filter "may use only what was known before that period's figure was reported", and asks for results on all periods too. The page covers July to December 2024 only, so only that half goes. With it: 13 of 15.
- **All 144 monthly files searched** for margin, EBITDAF, earnings, guidance, profit and outlook. Beyond the four known reports, none gives a half-year margin or operating profit, or a hint of one.
- **The regulator's figure is close.** The December 2024 page stops at 8 December. Carried on at its last four weeks' pace, it lands 1.2% under the reported margin (at its average pace, 5.9%). We were 0.6% over.

## Rivals

| Rival, 14 counted halves | Its miss | We won | Last 8 | Reads |
|---|---|---|---|---|
| Last half (named hardest) | 7.04% | 12 | 7 | worth building |
| The same, 2013 prospectus put in | 6.95% | 11 | 7 | worth building |
| Customer sales x latest ratio (mine) | 5.94% | 14 | 8 | worth building |
| Table without hedges, x latest ratio (mine) | 9.67% | 12 | 8 | worth building |
| Plain sum without close-outs and demand payments (mine) | 2.75% | 9 | 4 | caution |
| **Plain sum** | **1.08%** | **7** | **4** | **caution** |
| Year ago x growth in the sum (mine) | 0.85% | 8 | 5 | skip |
| Sum x latest ratio | 0.81% | 9 | 5 | skip |

**Does the plain sum count as a simple forecast?** Two rules bear on it:

- "If the company's interim update already covers part of the period, use that update as the forecast to beat." That fits an update printing the figure. This table prints no margin.
- "When a solo signal already passes, it is the forecast to beat", with "a 'verdict against solo' as well as the verdict against the simple forecast". This fits: the sum is the signal, and it passes alone (11 of 14, 7 of the last 8).

So: **worth building against the simple forecasts, caution against the plain sum.**

**Other studies differ.** Legend named two same-source sums as rivals beforehand, and one decided its skip. Weichai kept its plain sum as a side version, as here, though it beat the formula. ENAV had no such rival. By Legend's standard this is caution or skip.

## How firm

| Test | Named rival | With prospectus |
|---|---|---|
| Wins that must flip to lose the pass | 3 | 2 |
| Without July to December 2025 (seen, most influential) | 11 of 13 | 10 of 13 |
| Without the three halves after July 2024 | 9 of 11, too few | 8 of 11, too few |

It does not hang on one half. Last 8 without the seen half: 6 of 8.

## Leak or fit?

Neither. The carried-forward gap always comes from results already out, and the lines were committed before the margins were collected. Readable copies of four results papers were on the disk seven minutes before that commit; that they stayed unopened is the tester's word.

## Can the table be worked back?

No line or month can. From `periods.csv` and `margin.csv`, yearly growth in half-year generation volume and revenue follows within 0.06 points. Nothing is pushed. No personal details beyond the public commit identity.

## Exact changes needed in `results.md`

| Place | Change |
|---|---|
| Verdict | "**Verdict: worth building** against the simple forecasts (14 counted half-years; 12 won, or 11 with the company's own 2013 forecast put in; 7 of the last 8). **Against the plain sum of the same table: caution** (7 of 14, 0.78% against 1.08%). The formula's last step is not proven to help. Independently reviewed: see `review.md`." Delete "One reading would change that to…" |
| "Strict reading" bullet | "If nothing counted after the first such page, 11 half-years would be left, too few. The project's rules do not ask for that." |
| "The regulator's weekly figures" bullet | Add: "The page stops at 8 December 2024. Carried on at its last four weeks' pace it lands 1.2% under the reported margin; we were 0.6% over. If it had beaten us in two of the three later halves, the verdict would be caution. Check it before any live use." |
| Simple forecasts table | Add: "Customer sales x latest ratio (added by the reviewer), 5.94%, 14" |
| "One flipped win…" | Add: "The pass is lost after three flipped wins, or two with the 2013 forecast put in." |
| "reports up to 2018 are pictures…" | "Eight of the reports up to 2018 are pictures. Those and four later ones were typed by eye." |
| "read with every digit hidden" | Add: "Readable copies were on the disk." |
| "Rule slips: none known" | "One news page was opened before the terms were read. No document was downloaded before that." |
| "first earnings guidance" | "first earnings guidance we found since the 2013 prospectus" |
| Length | About 1,550 words; the brief asks for about 800 |

Before any push, drop the three generation columns from `periods.csv` and `out_first.txt`, and from the unpushed history.

## Not checked

The year to June 2014 on Quartr, the search for guidance, days of posting, and the regulator's page. No web or Quartr calls.
