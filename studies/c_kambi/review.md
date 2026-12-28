# Independent review: Kambi's margin from football results

28 December 2026. **Agreed: skip.**

## Rebuilt with own code (`review.py`, `out_review.txt`)

- **Signal:** all 48 quarters match, in match counts and values.
- **Forecasts:** all 23 rebuilt. Misses 7.76% against 7.77% (share of the average quarter) and 7.38% against 7.34% (share of the quarter itself). Won 14 of 23, last 8: 5. The hardest of the 44 rivals is the average of the last four quarters on both measures.
- **Sign:** right. Fewer wins by favourites means a higher margin. Turned round, the learned slope is always zero.
- **Slope:** learned only from earlier quarters. Overwriting the quarter's own and all later margins changes no forecast.

## Margins and dates (Quartr, 6 requests)

- 20 counted margins read in the quarter's own report, with its date; the other three as year-ago figures a year later. All 23 agree.
- Printed margin ranges agree where I saw them: July 2019, November 2024, April to November 2025, 2026.
- The report confirms the trading update of 5 April 2017.

## Is the word robust?

Yes. "Caution" needs a miss of at most 6.99% and 6.60%.

- 324 other rating settings: always skip; the best reaches 7.07%.
- Best slope picked afterwards: 7.15%, skip.
- Any one or two quarters left out: skip.
- 2016 on the new definition: skip.
- **Stricter reading of the rules:** the surprise is measured against "the four quarters before". The code accepts fewer for the first quarters of 2015, which feed the slope. With four full quarters we win only 11 of 23 and miss by 7.80% and 7.43%, both more than the rival. Still skip.

No rival used anything not in print: every earlier report and every range used was out by the cut-off.

## Mistakes

The shortcut for 2015 was not mentioned; added to results.md. So "14 of 23 won" is fragile, the word is not. No number in results.md was found wrong.

## Slips

- **Score 3 minutes 36 seconds after the inputs,** instead of 10. Commit times confirm it. Rules, signal builder and scorer did not change in between.
- **Seen before:** the project had seen all 23 margins and knew the four-quarter average was the best simple guess. That could only flatter our formula, and it failed anyway.
- **Private data:** the table of margins is not in git. Three restated 2016 margins are typed in `checks.py` and printed in `checks.txt`: public company figures, but the rule asked for no typed lists.
- No personal details or press headlines found in the committed files.
- My own: two Quartr calls ran beside a command on this computer. Nothing was refused.

## Left open

When each match file was put online is unproven. After a skip it does not matter.
