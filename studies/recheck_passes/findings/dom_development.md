# Dom Development: recheck of the pass (26 December 2026)

**Result: the formula as tested drops to caution. The same formula without its flat-price step is still worth building.** The recorded score was reproduced exactly first (28 of 31, 8.04% against 31.04%).

| Comparison | All 31 counted quarters | Last 8 | 2024 on (11) | Grade |
|---|---|---|---|---|
| **Grade A:** our formula against year ago x flat prices * | 25 won, 8.0% / 30.3% | **4 won**, 10.0% / 17.4% | 7 won, 9.7% / 20.3% | **Caution** |
| **Grade B:** our formula against itself without the price step | 14 won, 8.0% / 7.6% | 2 won, 10.0% / 6.4% | 5 won, 9.7% / 8.4% | **Skip** |
| **Without the price step** against year ago x flat prices * | 29 won, 7.6% / 30.3% | 7 won, 6.4% / 17.4% | 10 won, 8.4% / 20.3% | **Worth building** |

"8.0% / 30.3%" is our average miss, then the rival's. \* Found after the first scores were known, on 26 December.

## Which case applies

**The first one: grade A is below the bar, so the verdict for this formula drops at once.** The old test never gave "same quarter a year ago" the rise in flat prices, though it gave it to our own formula. With it, that rival wins 4 of the last 8. We need 5.

**The flat count itself is sound.** It misses by about a quarter of what the best forecast without it does. What failed is our price step.

## How sure

- **The drop for the main formula is a close call.** One more win in the last 8 would have kept the pass. Leaving out any one of the four lost quarters brings it back. January to March 2026 was lost by 0.3 points.
- **It also hangs on the price lag.** Checked after the scores: the main formula fails only if the rival uses prices from six quarters back, as our formula does. With any other lag from two to ten quarters it passes. I kept six, because the list was fixed before scoring.
- **The version without prices is solid.** It passes with every one of those lags, and whichever quarter is left out.
- **That version was chosen knowing its score.** It was named before the first test, but only as a side version.

## What I would use live

**Flats handed over x average revenue per flat of the last four quarters, with no price step.**

Last year's revenue x growth in flats also passes (28 of 31, 9.4%; last 8: 7 won, 5.4%), so keep it beside the first. Both are already on the scoreboard. Dates and lead do not change.

The list is in `lists/dom_development.md`, every number in `out_dom_tvs.txt`.
