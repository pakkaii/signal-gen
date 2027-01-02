# Independent review: Arendals Fossekompani, hydropower revenue

*2 January 2027. Numbers: `out_review.txt`, from `review.py`. Totals only.*

## Verdict: agree, caution

| | Ours | Hardest simple forecast | Won | Last 8 | Word without the cap |
|---|---|---|---|---|---|
| Share of the quarter itself | 8.1% | 17.4% | 13 of 17 | 6 | worth building |
| Share of the average quarter | 8.1% | 15.7% | 11 of 17 | 5 | caution |
| Same, against my harder mixes | 8.1%, 8.1% | 14.6%, 12.6% | 12, 12 | 6, 6 | caution, caution |

The lower word counts, so the verdict is caution with or without the cap. The signal itself is strong: no single forecast among the 621 or my 159 misses less than ours.

**Distance to the bar.** 70% of 17 is 12, but a result that one flipped win would lose is only caution. So 13 wins are needed, and 6 of the last 8. The second measure has 11 and 5. It is two wins short; `results.md` said one.

## What was rebuilt

Own code from the raw files (only the list of quarters with a usable company outlook was taken over): river value by hour and by day, plant limits, area share, currency, stops, all 621 simple forecasts and both measures. The largest difference from the tester is 0.05 million kroner, which is rounding. The typed revenue of 2017 to 2019 (10 quarters) agrees with the local papers without exception. Later papers change a year-ago figure by 1 million kroner at most.

## Findings

1. **The cap.** The rule says: caution at most if the last 8 periods were seen on both sides. Nobody had seen the river flow, so read word for word it does not apply. The tester applied it because the company's own output, which the river stands for, had been seen. That is the careful reading, and it changes nothing here.
2. **Normal water is a fair rival.** It uses only past years of the gauge, and season is a free step. Without every forecast that uses this gauge, ours wins 12 of 17 by both measures, against 21.2% and 17.6%. That is still caution.
3. **Fairness the other way.** Zone output and the last reservoir week may be printed after the forecast day. The tester's hardest forecasts do not use them. My harder mixes do in part, so they are, if anything, too kind to the rivals.
4. **The step for work at Flatenfoss** rests on a stronger reading than the reports give. They announce one turbine under repair with "somewhat" lower output, then dam work with "slightly" lower output. Nothing suggests it was chosen to help: it makes the forecasts worse (8.1% against 7.3% and 7.1% without it). Both reports were in print on the forecast days.
5. **River values.** All days of 2018 and 2019 carry the mark "corrected". Nearly all from 2024 on are still marked raw or only checked, so they are close to what was seen then. If the first values were off by 6% at random, our miss would be about 8.3%, and the word caution in most draws.
6. **Plant limits** are today's. With limits a tenth lower or higher the word stays caution, so a small change since 2018 would not matter. The area share hardly matters either.
7. **January to March 2018.** The subtraction is right; the paper of May 2019 prints the same figure. Its report date is unknown, but reports of that time came 38 days or more after the forecast day. It may count. Without it the verdict is caution too. No number is given, because that would give the quarter away.
8. **July to September 2026 is confirmed.** The parent company's revenue for the quarter is printed in the [report of 10 November 2026](https://web.quartr.com/m/sources/s44118981934), and the [nine months of AFK Vannkraft](https://web.quartr.com/m/sources/s69557938494) less the first two quarters agrees within rounding.
9. **Is the figure material?** Yes, now: 14% of group revenue and 78% of group operating profit in the first nine months of 2026. In 2018 and 2019 it was well under a tenth of revenue. Other income was 1 of 382 million kroner in those nine months, so the line is almost only power sales.
10. **Kilandsfoss** started in July 2026. The reports do not say whether its power is in this line. All of it would be about 8% of the other two plants' output, a third under 3%. A live version must check this.
11. **One printed output figure differs:** July to September 2024 is higher in the report of a year later than in the first print. It is used only in a check after the score, where the average gap becomes 3.3% instead of 3.7%.
12. **Order of work.** The rules were committed at 11:42 UTC. The first river and price requests are logged at 11:43 and 11:44. The plant list and the layout of the papers were read before. Year ago, limit and hourly price come from the scouts, who had seen revenue, output and price since 2024, but no flow.

## Fragility

- Leaving out each quarter in turn: caution every time.
- Measure 2: one lost quarter was within 1 million kroner and a second within 2 million.
- Later variants with daily prices would reach the full bar. They were not the main form and do not count.

## Simplest form for a live version

Revenue of the last four quarters in print, divided by the river's value in those quarters, times the river's value now. Daily flow and daily price, Bøylefoss only or both plants, no step for stops. The misses are 6.1 to 6.2%, with 14 of 17 won by both measures against the tester's hardest forecasts. This was chosen after the scores, so only new quarters can prove it. Keep the turbine limit.

## Private figures and key

- New commits and tracked files: no revenue, output or price by quarter from the 2018 and 2019 papers or from SMARD, no signed misses, no score without one named quarter.
- **One thing for the main session to decide:** `frozen_choices.json` (`company_words`) and the list `INLINE` in `score.py` show in words what one private paper of 2019 expected for that year. That is a statement about one named period. It is in the commits from f25fca6 on. I did not change frozen files.
- The key: `get_data.py` reads it from a git-ignored file, sends it as a header to NVE only, and does not print or log it. The request log holds no key. I did not open the key file.
- No personal details or account names were found.

## List of extra simple forecasts, written before any of them was scored (2 January 2027)

Seen before writing it: the tester's results and the local file by quarter. None of the forecasts below had been worked out. None uses this quarter's flow at the gauge. "Normal water" is what the river brought on average in the same quarter of the ten years before, turned into energy with the plant limits.

Water guesses for the quarter (each later multiplied by the quarter's price):

1. **Normal water, quarter average** (the tester's own) and **normal water day by day** (average energy of the same calendar day in ten years, times that day's price).
2. **Middle value** of the ten years instead of the average.
3. Normal water moved by the **reservoirs of the zone at the start of the quarter**, against their ten-year average for that week; full move and half.
4. Same with the **average filling during the quarter**; full and half.
5. Same with the **reservoirs of the neighbouring zone NO1**, and of the whole country; full and half.
6. Normal water moved by the **river before the quarter began**: the last 30 days, and the last quarter, each against its own normal; full and half.
7. Normal water moved by the **zone's hydropower output** against its average in the same quarter of the years since 2020; full and half. For 2018 and 2019 normal water stays as it is, because the output table starts in 2020.
8. Normal water moved by the **zone's water inflow** (output plus change in reservoirs), same way; full and half. For 2018 and 2019 by the change in reservoirs alone is not possible, so normal water stays.
9. Averages of guesses 3, 6 and 7.

Each water guess is used in six ways: on its own without any base (water x price); on revenue a year ago; on the last quarter in print; on the last four pooled; on the last eight pooled; and half a year ago, half last four pooled.

Combinations:

10. The average of the best three and of the best five forecasts of the tester's list with different movers or bases; the middle value of all forecasts in the tester's list.
11. The average of the best of the tester's list and the best of mine; the average of my best two.

What is reported: the hardest of all for each measure, how often ours wins against it, and the lowest number of wins against any single forecast with a miss within a tenth of the hardest. Also the verdict if "normal water" is ruled out as a rival, because it uses the same gauge (its past only).

Not possible from local files: the price of a neighbouring zone (not needed, the price of the plants' own zone is public), price futures, rain and snow.
