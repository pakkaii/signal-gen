# Independent review: MMG half-year revenue

*27 December 2026. Numbers from `review.py` and `review_read.py`, printed in `out_review.txt`. Nothing was downloaded.*

## Verdict

**Build with caution. I agree with the tester's word.** The tonnes MMG reports cut the average miss from 8.7% to 3.0%, so the report does tell you the revenue early. But the best simple forecast without those tonnes was still closer in 6 of 19 half-years, so our formula won 68%, not the 70% a pass needs.

| Grade | Rival | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| **A, the verdict** | average of output guidance and last half, new prices | 3.03% | 8.67% | 13 of 19 | 7 | **build with caution** |
| B, our extra steps | one ratio for all metals together | 3.03% | 2.44% | 9 of 19 | 3 | skip |

- **Grade B in plain words:** a sum with a single ratio did better than the main formula. The metal-by-metal detail and the hedges did not earn their place. The simple sum itself also gets "caution" against the same rival (13 of 19).
- **How much is bookkeeping: nearly all.** Revenue is tonnes times price, and the company prints the tonnes. Even with no accounts at all, tonnes x market price misses by 7.9%. The result shows that the report settles the number 20 to 55 days early, not that anyone has overlooked it.

## One rival that points the other way

The frozen list lacked one obvious rival: **the mines' yearly output guidance x the market price**. It misses by 7.98%, less than the frozen hardest (8.67%), and our formula beats it in 16 of 19. Read mechanically ("the hardest is the smallest average miss"), that would turn caution into **worth building**, and it would survive one flipped win.

I do not take it. I wrote and committed beforehand (`review_candidates.md`, e4f09be) that a rival added in review can lower the verdict but not raise it. A pass should beat every sensible simple forecast. Six of them, all missing by less than 9.3%, still hold our formula to 13 of 19: the frozen hardest, the same without hedges, guidance split like last year (alone and with last half), the middle of three, and guidance with by-products moved too, averaged with last half. The gap between 7.98 and 8.67 is also far too small to choose between them.

## What I checked

1. **Score rebuilt with my own code.** 13 of 19, 3.03% against 8.67%, last eight 7. All 28 scored half-years match `out_first.txt` for our formula and the hardest rival. I rebuilt 18 of the 22 frozen rivals, not the four on growth and season; the tester has those at 13.7% or worse.
2. **Tonnes.** My own reader went through all 29 June and December reports from 2012 on. It confirms 733 entries, and 38 more as sums per mine. The other 50 it could not read cleanly. Those that touch counted half-years I read by eye (Golden Grove 2016, Dugald River 2018, both 2019 reports), and both 2011 reports as well. No error found. Guidance checked in three reports (June 2012, 2015, 2026): correct.
3. **Revenue.** 182 of 185 totals and metals match my reader; the other three I read by eye and they are right. All second halves are the year less the first half, first prints. Hedge results from 2023 on agree with the notes to the accounts.
4. **Order.** The rules and the scorer did not change after 2a8b4dc; the first output never changed. The revenue commit and the score are 57 seconds apart. What the files cannot prove: some results documents were already on disk at the first commit, and eleven more were downloaded in the two minutes before the amendment was committed. That no figure was looked at rests on the tester's word.
5. **First half of 2011: rightly dropped.** The December 2010 report prints output only, no sales. The March 2011 report gives sales for October to December 2010, the June 2011 report for January to June 2010. July to September 2010 was missing on 5 August 2011. The change was committed before the revenue inputs and went against the tester's own interest. **With it: 14 of 20, exactly 70%, but 13 of 20 if one win flips, so the frozen rule holds it at caution.**
6. **Second half of 2018.** The first score counts. With the base put right the miss is 1.8% instead of 3.4% (the tester's 1.4% repairs zinc only). It is a win either way: 13 of 19, 2.94%.
7. **Exclusions.** All fixed before scoring. They cost the formula wins, not losses: it would have won all four. With all four, 17 of 23 and caution (one flip loses 70%). One reason is weaker than stated: Las Bambas could have been left out of early 2016 mine by mine. The real trouble there is that the June 2016 report no longer lists Century, so the formula breaks (28% too high).
8. **Timing.** Reports came 15 to 39 days after the half-year and 20 to 55 days before the results. Filing dates agree with the dates in the web addresses. Two profit notices came before the forecast day (January 2019, July 2025); neither gives revenue.
9. **World Bank prices.** The file of 2 December 2026 already holds November. Between that file and the one of 3 November no price since 2010 changed. If the last month were not out yet, the score is 12 of 19, caution.

## Robustness (frozen hardest rival)

| Half-years | Won | Our miss / rival's | Word |
|---|---|---|---|
| Before 2020 | 9 of 14 | 2.9% / 7.3% | caution |
| Since 2024 | 4 of 5 | 3.4% / 12.5% | too few |
| Without our two best (H1 2024, H1 2019) | 11 of 17 | 3.1% / 5.7% | caution |
| One win more | 14 of 19 | | caution, because one flip takes it back |
| One win fewer | 12 of 19 | | caution |
| Any one half-year left out | | | caution, all 19 times |
| Ours without the hedges | 13 of 19 | 2.6% / 8.7% | caution |
| With 2020 to 2023 (not counted) | 20 of 27 | 4.0% / 12.6% | worth building |

The mean gain is 5.6 points with a standard error of 2.4, so the smaller miss is probably not luck. A share of 13 in 19 could be (8% by coin toss). "Skip" is far away: it would need a rival within 10% of our miss, or under half won.

**Hedges:** adding the published ones made four of the five latest forecasts worse. The largest miss (H1 2026, 6.3% too high) falls to 1.8% without the hedge step.

## Corrected in results.md

Verdict line and reasons; the one-flip rule (the draft said that taking out one loss gives "worth building"; under the frozen rule it does not); the harder rival; the simpler sum did better, not "as well"; what the order of work can and cannot prove; the price-file check.

## Not confirmed

How fast World Bank prices appeared before 2026; that no revenue was seen early; the exchange's written permission, which the owner reports; analysts' forecasts.

## My own limits

I read the tester's code and results before writing mine, so the rebuild is separate but not blind. Two of my 13 rivals and both mixtures had already been scored by the tester, and I had seen those results. After the first run I added section 10 of the output for information. One line there, half guided output x price and half last half, misses by 8.40% and we win 15 of 19. It is not counted.

Forecasts of a reported figure, not investment advice.
