# Largo: independent review, 28 December 2026

**Agreed: skip,** on both measures. The code is `review.py`, its output `out_review.txt`.

## 1. Rebuilt

My own code, starting from the raw customs file and exchange rates, gives the same 19 forecasts and the same 216 simple ones.

| | Share of the average quarter | Share of the quarter itself |
|---|---|---|
| Ours | 25.3% | 23.5% |
| Hardest rival, as scored | 11.7% | 14.6% |
| Hardest rival, printed information only | 10.9% | 14.1% |
| Won, as scored / printed only | 6 / 7 of 19 | 6 / 7 of 19 |

## 2. Inputs

- I found 17 of the 19 sales figures in the saved reports. The other two, October to December of 2018 and 2025, also check out: one as full year less nine months, one in the management report.
- All nine counts of tonnes sold match Largo's dated notices.
- Eleven release dates, 2024 on, fit Quartr's calendar of results calls. The dates of 2018 and 2019 were not checked outside Largo's own papers.

## 3. The rival's price

- **For leaving it in:** the price was quoted in the trade press every week, and our rule calls a published price a free step.
- **Against:** the exact quarterly average was not in print for free, and a rival must not know more than a reader did on that day.
- **My ruling:** the rival keeps a price, but only from quotes already printed.

It was a wider problem than results.md said. The average was unprinted in 15 of 19 quarters, not only in 2018 and 2019.

I collected the dated prices in Largo's earlier papers and notices. No trade press series was saved. Three ways to use them:

| Rival's price | Its miss | Ours wins | Verdict |
|---|---|---|---|
| Average drawn through the dated quotes | 10.9% (14.1%) | 7 of 19 | skip |
| Last quote only | 19.0% (18.6%) | 9 of 19 | skip |
| Last printed quarterly average | 25.0% (23.0%) | 10 of 19 | skip |
| No price at all | 29.5% (28.4%) | 11 of 19 | caution |

"Caution" needs a rival that ignores prices printed in Largo's own papers. That breaks our rule, so the word stays **skip**. Leaving out any one quarter changes nothing. I chose these three ways after seeing the score. They could have raised the verdict, but did not.

A second late input: the revenue guide of 17 July 2018 was used for a forecast dated 10 July. Without it the rival misses by 12.1% instead of 11.7%.

## 4. Did our formula get what it was promised?

Yes. Every customs price covers the right three months. The first print and the later year-ago column agree in every counted quarter. Later totals imply a lower figure for January to March 2018. With that, over all 19 quarters: 24.4% against 12.1%, 6 won, skip. With corrected tonnes too: 24.3% against 11.9%, 6 won, skip.

Largo's notices also counted tonnes that were never booked as sales, in three quarters and not one. Taking them out uses some hindsight: 22.3% against 11.7%, 7 won, skip.

## 5. Slips

- Rules, inputs and score were committed in that order. The score's output is unchanged, and the input fingerprints match.
- Four of Largo's notices were saved minutes before the rules were committed. The rules file does not list them as opened.
- No table and no personal detail stands in the files or in any commit. `check.py` holds a few single figures.
- The request log has no headlines, in any version.
- vanadiumprice.com offers long European price charts. The rules say no free series was found. Whether the charts are free was not checked.

## Corrected in results.md

The final word, the rival's price, the late revenue guide, the extra supply tonnes, the "newest value" check, and two sites opened but not named.

One request was used, to Quartr.
