# Independent review: Mongolian Mining half-year revenue

*27 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded.*

## Verdict

**Too few quarters to judge. I agree with the tester.** There are 11 countable half-years and the project asks for 12. The rule won 6 of 11, missing by 8.7% on average against 12.5% for the best forecast without tonnes. With one more half-year on the same pattern that would read "build with caution", never "worth building": even 7 wins of 12 is 58%, and a pass needs 70%.

## Should it get a live forecast for the second half of 2026?

**Only as an experiment.** It should not be shown as a forecast to rely on.

- It passes the test fixed beforehand (miss at least 10% smaller, at least 6 of 11 won) with no win to spare.
- One half-year does the work. Without the first half of 2017 the rule misses by 8.7% and the best simple forecast by 7.3%.
- Since 2024 it misses by 13.8% and the best simple forecast by 6.3%; it won 2 of 5.
- The gain is 3.8 points a half-year with a standard error of 6.1, so it could easily be chance. The middle gain is 0.9 points.
- This half-year is a hard and useful trial. The official price is up about 45%. When it rose 18% in the second half of 2025, the company's own prices fell and the rule came out 32% too high.

If it is saved, save the main rule as fixed, beside "half the price move", "no price step" and the two simple forecasts. "Half the price move" looks best in hindsight (6.6%), but it is not the rule that was tested. One result will not settle the question.

## What I checked

1. **Score.** Rebuilt with my own code. All 11 forecasts match `out_first.txt`. I did not rebuild Hidili's score.
2. **Prices.** My own reader went through all 166 bureau pages, and I read 8 of the State Council pictures by eye (July, September and October 2016; January, May, October and November 2017; August 2018). All 316 ten-day prices agree. The price for late April 2016 is on a text page, not a picture; it is right too.
3. **Tonnes and revenue.** Tonnes from 39 notices and revenue for 25 half-years agree with the tables. I read 15 notices and 15 revenue lines by eye.
4. **Order.** Rules and scorer have not changed since f6765a0. The results announcements were saved after that commit. Inputs and score are 63 seconds apart, and the results announcements were on disk for about 50 minutes before the score. That no forecast was tried in between rests on the tester's word.
5. **Second half of 2016.** The choice changes no win. The tester's 950 thousand tonnes gives a miss of 9.6%. The notices printed later say 955 (10.0%). Rounded tonnes, anywhere from 800 to 1,000 thousand, give 4.6% to 14.1%. The best simple forecast missed that half by 65%.
6. **February 2016.** Harmless. Any price from 450 to 600 yuan leaves the rule's miss unchanged and moves the best rival by less than 0.1 points. Six wins each time.
7. **Files.** No price page, picture or price table is in git. `checks.txt` does hold half-year averages worked out from the bureau's prices, which its terms allow. The draft said that only fingerprints and scores were published; corrected.

## Missing rivals

I wrote the list first (`review_candidates.md`, a4e786e). It is not blind: I had read the tester's scores. The tester had given "half the price move" and "one month earlier" to the tonnes rule only.

| Added forecast without tonnes | Its miss | Our rule won |
|---|---|---|
| Last half x price in yuan | 12.4% | 7 of 11 |
| Last half x price one month earlier | 12.4% | 6 |
| Middle one of three simple forecasts | 13.1% | 5 |
| Mean of last half and year ago, price one month earlier | 13.4% | 5 |
| Mean of last half and year ago, price in yuan | 13.5% | 6 |
| Last half x half the price move | 14.0% | 6 |
| Mean of last half and year ago, half the price move | 16.2% | 8 |
| Last half x price x usual season | 30.4% | 7 |

None is clearly harder than the tester's best (12.5%). Two of them hold our rule to 5 wins of 11, which shows how thin "6 of 11" is. The company gave no sales target, so there is no guidance rival.

**One rival I could not score:** the company's coal is auctioned on the Mongolian Stock Exchange, and the prices are public. That is closer to its own price than the Chinese average. Its notices print enough for one half-year only: in the second half of 2024, "last half x its own auction price" missed by 4.9%, our rule by 13.3%. The exchange's terms have not been checked.

## A mistake in the draft

The draft said the notices show one total tonnage, so nobody could see the shift to cheaper coal in the second half of 2025. **That is wrong.** The notices of April and July 2025 and January 2026 print the grades. Mid-ash coal went from 30% to 38% of the tonnes, and this was public on 20 January 2026, before the forecast was made.

It would not have saved the forecast. Working by grade still gives 28% too much instead of 32%. Coal revenue per tonne fell 12%: 3 points from the mix, 3 from lower prices within each grade, 5 from less thermal and other coal. The main error was the price step, because the official price rose 18%. The notices of 2026 do not print the grades.

## Changed in results.md

Status and verdict line; the answer on the live forecast; the explanation above; the added rivals; the auction price; what is published from the price table. The first score is unchanged.

## Not confirmed

The dates of the profit alerts (the alerts are not on disk); that no forecast was tried early; the exchange's permission, which the owner reports; whether the bureau has changed old pages since it first published them.

Forecasts of a reported figure, not investment advice.
