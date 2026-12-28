# Review of the PRIO test

*28 December 2026, by a second reader with own code (`review.py`, `out_review.txt`).*

## Word: "skip", lowered from "build with caution"

**The draft's sums are right.** All 17 forecasts and the hardest rivals match the saved ones to 0.0005%. So do wins and misses.

**A fair rival was missing.** PRIO prints its own stock of oil in the results releases. The rival is (production + opening stock − usual stock) × Brent. Usual stock is this quarter's production times the average of stock ÷ production over the last four quarters. It misses by 7.6%, 7.1% and 5.8%; we miss by 6.6%, 6.7% and 5.0%, and win 9 of 17 (last 8: 5). On the second measure we are only 6% closer; 10% is needed.

**This is narrow.**
- It came from my third list, written before it was scored but after the first two were. Of 33 extra rivals it alone gives "skip".
- Usual stock over two quarters: "skip" too. Over three: "caution".
- Three single quarters, each left out alone, bring "caution" back.
- Where 2017 and 2018 releases print no stock, I rolled it forward from production and sales.

## The questions

1. **Second measure.** The frozen rules name both readings (own years, and all in dollars), and the lowest of three counts. All three gave "caution" before the new rival.
2. **Ratio.** The rules' words are the frozen formula; the scorer departs from them by up to 0.45%. 6.6%, 6.7%, 5.0% against 6.7%, 6.7%, 4.9%. Same word.
3. **Inputs.** I read all 17 quarters' barrels again, month by month, seven of them from picture-only notes. No error. All are at PRIO's own share (Albacora Leste 90%, Peregrino 40%, later 80%). Sixteen of the 17 revenue figures agree with the releases or Quartr; results dates fit Quartr's calendar.
4. **Production as a rival is fair.** It is in print the same day. No rival uses anything printed later. Without production rivals the word stays "caution".
5. **One purchase.** Without the first Peregrino purchase the word is "skip" even against the old rivals. No single quarter changed the old word, but 12 of 136 pairs did.

Plain barrels × Brent beats our formula (6.3%, 6.1%, 4.3%) and would be "caution" here, but was not the main formula.

## To take out before publishing

- `frozen_choices.json`, line 26, `by_me`: the rounded size of the sale agreed for April to June 2019. In every version since 44572d0.
- `frozen_amendment.json`, line 10, `plan`: the rounded size of the hedge for early 2020. In every version since 6abbfee.

I searched every version of every file for all barrel, production and stock figures we hold. Nothing else, no headline.

Weaker: the misses by quarter in `checks.txt` (part 8), with the revenue table, let a reader estimate how sales moved. Outside this folder, `studies/idea_scout/stockpile_2026-12-24.csv`, already public, holds a press link with a production figure.

## If a forecast for October to December 2026 is saved

- **Ours:** barrels of the three months (December note) × average Brent × (revenue of the last four quarters ÷ the sum of their barrels × Brent). Save plain barrels × Brent beside it.
- **To beat:** the stock rival above; also production plus all of last quarter's unsold oil.
- **Peregrino:** no adjustment. Take the share the note prints; if it changes, count from the closing day.
- **Trading arm:** the notes count only oil from PRIO's fields. At the end of 2025 it also held oil for trading. Reselling it would lift revenue above our formula. Do not adjust; leave it out of the stock.
- **Results:** the call is on [10 March 2027](https://web.quartr.com/m/events/794682), the release probably the evening before.
