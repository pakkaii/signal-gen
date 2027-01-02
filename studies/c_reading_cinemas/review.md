# Review of c_reading_cinemas (Reading International, quarterly revenue from the cinema chains)

*Independent review, 2 January 2027. Own code: `review.py`, output `out_review.txt`.*

## Verdict

**I disagree with the draft's word. It should be "caution", not "skip".** The draft's figures are right; its treatment of one purchase is not what its own rule says. I agree with the draft that this is not "worth building".

| | Share of the quarter | Share of the average quarter | Won | Last 8 | Word |
|---|---|---|---|---|---|
| First score, rebuilt | 6.8% against 7.3% | 6.7% against 7.2% | 19 of 35 | 6 | skip |
| **Purchase rule applied to every purchase** | **6.1% against 7.6%** | **6.0% against 7.4%** | **20 of 33** | **6** | **caution** |
| The same, up to 2019 | 5.3% against 4.4% | 5.3% against 4.6% | 12 of 22 | | skip |
| The same, since 2024 | 7.9% against 10.6% | 7.8% against 10.8% | 7 of 11 | | too few |

The hardest simple forecast of the first two lines is half the same quarter of the last three years and half the average of the last four quarters. In the two parts it is another one.

## The open point: Marcus and the Wehrenberg cinemas

**The frozen rule, word for word:** "A chain is left out for the quarters in which a purchase of more than a tenth of its size is in this year's figure but not (fully) in last year's: AMC October 2016 to March 2018 (Odeon, Carmike, Nordic), Marcus January 2019 to March 2020 (Movie Tavern). Smaller ones stay in: Starplex by AMC in December 2015, Rave by Cinemark in May 2013. Sizes from memory, to be checked".

The rule comes first and the list applies it. The freeze itself says the sizes are still to be checked. Putting the list right is therefore carrying out the rule, not choosing a new one.

**The size.** Marcus's annual report for 2016 (on Quartr, page 84, March 2017) says revenue would have been 607.934 million dollars had the cinemas been owned all year. Revenue printed in that report was 543.864 million. The purchase adds 64.1 million, or **11.8%**. Moving the two weeks already included (5.1 million) to the other side makes it 12.8%.

**The draft's "6%" is a mistake.** It compares 607.934 with 574.324, which is 2016 worked out again under the accounting rules of 2018. The 607.934 was first printed in March 2017, before that change, and was repeated unchanged.

**So the rule as frozen required leaving Marcus out from October 2016 to December 2017.** The start follows the frozen list's own habit: a chain is out from the quarter of the purchase.

**All other purchases, same measure:**

| Purchase | Size | By the rule | Effect |
|---|---|---|---|
| AMC: Odeon, Carmike, Nordic | 62% together | out, as frozen | none |
| AMC in January to March 2018 (only Nordic missing a year before) | 6.1% | should be back in | none: AMC reported only 3 days before Reading |
| Marcus: Movie Tavern, 2019 | 17.8% | out, as frozen | none |
| Cinemark: Rave, May 2013 | 9.7% | stays in, as frozen, but only just | see below |
| AMC: Starplex, December 2015 | about 6%, estimated from its number of screens | stays in, as frozen | none |

Cinemark's purchase in Argentina (2011) and AMC's of December 2012 were fully in the year-ago figure before those chains are first used. Sales of cinemas (Cinemark's Mexico, November 2013) are not in the rule, and I added nothing for them.

**If Rave is taken out too:** 6.2% against 7.7%, 19 of 32 won, caution. With Rave out and Marcus left as frozen: skip. So Marcus alone decides.

**How it stands if the matter stays doubtful.** The rule says "size" and not "revenue". I read revenue, because it speaks of what "is in this year's figure". By price paid against total assets Wehrenberg would be 7% and the word "skip". The correction was also found after the score, by looking at two bad quarters. Whoever does not accept it should record "skip, near miss". Neither reading allows "worth building".

## Does the word hold?

- **One quarter left out:** caution in all 33 cases. Two left out: caution in 517 of 528.
- **Dropping the two quarters is part of the gain.** April to September 2017 falls out because Marcus was the only chain in time. If all 35 stay and the purchase is taken out of Marcus's 2017 growth instead: 6.2% against 7.3%, 20 of 35, caution.
- **Marcus out in 2017 only:** caution. **Minimum lead of 1, 3, 4, 7 or 10 days instead of 5:** caution each time. **Share of revenue abroad 0%, 40% or 60%:** caution each time.
- **Simple forecasts nobody had named** (three-year mixes with other averages, four years, a three-way mix, each with and without currency): the hardest misses by 7.5%. Still caution.
- **Weak side:** up to 2019 plain averages beat the chains. Since 2024 our forecast is 4.7% too high on average.
- **Shorter forms (never decide):** Cinemark alone, 5.6%, is better than our average of the chains. Grade B stays skip.

## Why 35 quarters and not 42

There are 42 quarters outside 2020 to 2023 from April 2012. Seven have no chain out at least 5 days before Reading: April to September 2012, January to September 2013, July to September 2015, January to March 2019. I worked out the same seven from the filing dates. The freeze lists them and was committed before the inputs. In six of them the nearest chain was 4 days ahead or less. In the seventh, January to March 2019, Marcus was 15 days ahead but is out for Movie Tavern. No sign of a quarter left out after looking.

## What was checked

- **Score:** 35 of 35 forecasts equal to `out_first.txt`, with 64 simple forecasts and the average of the two hardest. Same hardest one, same wins.
- **Inputs:** all 155 chain values and results days and all 66 Reading values and first days, read again from the saved filings data with other code. No difference.
- **Against Quartr:** 13 of 13 Reading quarters (2019 and 2024 to 2026) are equal. Cinemark's four quarters add up to the annual figures for 2012 and 2013.
- **Results days:** Quartr dates Reading's reports on the day used or a few days later, so the days used are on the careful side. The chains' days were rebuilt from the filing index; I did not compare them with Quartr again.
- **Currency step:** the rivals get the same step with the same weights, and each also stands without it. Rates are averages of a quarter that is already over.
- **Order:** rules, inputs, first score, in that order in git. `score.py`, `frozen_choices.json`, the input lists and `out_first.txt` have not changed since their commits. The steps are about a minute apart, so "nothing seen before" rests on the tester's word and on the scripts, which print dates only.

## Mistakes found and fixed in results.md

1. The verdict word, with a dated line saying why, and the table.
2. The "6%" for Wehrenberg (different accounting on the two sides).
3. Sizes of the other purchases added. `frozen_amendment.json` still holds the 6% and was left as it is.

## Doubts that remain

- The correction came after the score.
- 11 quarters since 2024 carry the gain.
- Public US box office totals could be a harder simple forecast. They were not available and are not tested.
- The split of Reading's revenue by country was not checked for later years. The word does not depend on it.

## Slips

- The tester's log shows several Quartr calls within one second, in line with the slip the tester reported.
- Mine: the last of my 10 Quartr calls (the limit) was logged late, after the first commit of this review. Each call was alone in its message. No other web request.

Forecasts of a reported figure, not investment advice.
