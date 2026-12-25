# Independent review: Yamato Holdings, parcel revenue (25 December 2026)

**Verdict agreed: skip.** Every number reproduces and no fault in the formula explains the result. One thing needs fixing before anything is pushed: **the parcel counts and unit prices can be worked back from two committed files.** Code: `review.py`; output: `out_review.txt`.

## What matches

**Forecasts.** I rebuilt all 49 quarters from the input tables with my own code: main formula, three side versions, nine rivals. All 681 values agree with `periods.csv` to its rounding. `score.py`, run again in a separate folder, gives the same two files.

| Quarters | Our miss | Hardest named rival | Won |
|---|---|---|---|
| Outside 2020 to 2023 (33) | 1.71% | 1.67% | 19 |
| Last 8 | 0.76% | 0.97% | 4 |
| All 49 | 1.57% | 2.17% | 34 |

**Inputs.** All were checked against the saved documents, not a sample.

| Input | Result |
|---|---|
| Monthly counts by product, 164 notices | 322 of 322 match |
| Notice dates | 164 of 164 match |
| Year-to-date volume and unit price, in the same column | 99 of 99 match |
| Company's yearly volume and price forecast | 96 of 96 match |
| Printed yen line | 32 of 32, 18 of them JPY 1m apart (rounding) |
| Results dates | 54 of 54 on the front page of the results notice |
| Volumes against the sum of the monthly counts | 99 of 99 agree within rounding |

## Is the figure sound?

Yes, for this purpose.

- **No year-ago comparison is broken in 2021, 2023 or 2024.** In all 87 cases where a later document prints the figure again, volume and price equal the first print. The segments changed; the parcel lines did not. Adding Kuroneko Yu-Packet in 2023 left the year-ago column as it was.
- **The one real change of mix is April 2015.** Mailbox parcels then began inside the average price, which `results.md` does not say. Without April 2015 to March 2016 it is 1.67% against 1.56%, 17 of 29. Still skip.
- **The yen line points the same way.** It runs 0.26% above volume x price. Scored against it: 2.13% v 1.99%, 11 of 22. With the forecasts rebuilt on it too: 2.15% v 1.89%, 11 of 22.
- **A second check:** for the year to March 2025 Yamato also prints quarterly unit prices. Our eight derived ones are within 1 yen.

## Is the rival fair?

Yes. It uses three reported quarters, the newest being the one before the forecast quarter. All were out before the forecast date in all 49 quarters. It needs no counts, so it is known 85 to 96 days before the results, against 20 to 34 for the counts. `results.md` does not say this.

## Is anything in the formula a mistake?

No. The list-price step is added once and taken out a year later, as the rules say. The two big misses come from repeating the last yearly price change: too low when contract prices jumped in October 2017, too high a year later. That is a weak idea, not an error, and the rival shares it. The step was written down before any price was read.

## Problems, by importance

1. **Publisher figures can be worked back from committed files.** `results.md` says counts and prices stay on this computer. That is true of the tables, but not in effect.
   - **`periods.csv`:** columns `last_quarter`, `counts_x_last_price`, `year_ago`, `year_ago_x_parcels` and `reported_jpy_bn`. With one quarter's parcel total known (it is on Yamato's site), the other 48 totals and average prices follow within 0.1%. The other `counts_x_...` columns and `S1` to `S3` add more of the same.
   - **`out_first.txt`:** the quarter-by-quarter block has the same columns as percentages. It gives the totals within 0.03%.
   - **Smaller:** the table in `results.md` (reported and ours) gives later average prices to anyone who already has five in a row. `frozen_choices.json` quotes one company forecast of parcels and price.
   - Monthly counts cannot be worked back from any of these.
   - None of these commits is on the remote yet. Deleting the files now would still leave them in the local history.
2. **Two rows of the first table use a rival that was not the hardest there.** For 2020 to 2023 the hardest was counts x year-ago price: 1.72%, and we won 7 of 16, not 15. For all 49 it was counts x last quarter's price: 1.96%, 31 won. For 2024 on it was year ago x parcel growth: 0.56%, 2 of 11 won. The verdict does not change, but the 2020 to 2023 row looks better than it was.
3. **"Ten results documents" is wrong.** The request log shows 16 downloaded before the freeze: 13 supplements or slide decks and 3 results notices. That they were read only with digits masked is the tester's word.

## Order of work

Rules and scorer were committed at 13:46:17 UTC. The first download after that was at 13:46:37. Inputs followed at 14:19:11 and the first score at 14:19:44. `score.py`, `steps.csv` and `frozen_choices.json` have not changed since the freeze.

## Exact changes needed in `results.md`

1. Verdict: replace "Not independently reviewed." with "Independently reviewed: see `review.md`."
2. Verdict: after "needs no counts" add ", so it is known 85 to 96 days before the results".
3. First table: rename the column "Hardest simple forecast" to "Year ago x latest growth (hardest on the 33)". Below it add: "In other periods another rival was harder: 2020 to 2023, counts x year-ago price (1.72%, we won 7 of 16); all 49, counts x last quarter's price (1.96%, 31 won); 2024 on, year ago x parcel growth (0.56%, 2 of 11 won)."
4. Figure: replace "about 0.25% higher" with "0.26% higher", and add: "No year-ago figure was restated in any later document. Mailbox parcels started in April 2015 inside the average price; without that first year the result is still skip (1.67% v 1.56%)."
5. "What was seen first": replace "Ten results documents were opened early with every digit masked" with "Sixteen results documents were downloaded before the rules were fixed, and read only with every digit masked".
6. Rounding: replace "15 to 20 wins" with "15 to 20 wins in nine redraws out of ten".
7. Sources: "only our forecasts, totals and scores are published" is true only once `periods.csv` and the quarter-by-quarter block of `out_first.txt` are local. Then replace "All 49 quarters are in `periods.csv`" with "The full table stays local".

## Not checked

- The next results date (Quartr's calendar).
- What the correction of September 2018 changed: the original is not online.
- No web requests and no Quartr calls were made for this review.
