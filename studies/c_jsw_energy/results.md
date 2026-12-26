# JSW Energy: does India's daily plant report forecast its generation?

*Draft, not yet independently reviewed. 26 December 2026.*

**Verdict: skip.** The rule fixed beforehand won 8 of 17 quarters. It missed by 4.3% on average, against 4.1% for the best simple forecast. The plant report does follow JSW's output closely. The rule failed because it used one ratio for coal and hydro plants together, and that ratio broke in October 2021, when the report stopped covering three quarters of one large plant. I wrote that weakness down before scoring. Two side versions that avoid it did better, but a side version cannot rescue a verdict.

**How much is plain arithmetic.** Much of it. JSW reports what its plants send out, and the government counts what the same plants make. For hydro the two differ by about 1% nearly every quarter. For coal they differed by about 9% until 2021, the power the plants use themselves. An investor learns the volume about four weeks early, not the price or the profit.

## What was tested

- **The figure:** net generation (power sent out, after the plants' own use) of JSW Energy's coal, lignite and hydro plants, in million units (1 million units = 1 million kilowatt-hours). Wind and solar are left out because the daily report does not cover them.
- **Share of the business:** these plants earned about 72% of the revenue of JSW's main companies, added up before eliminations, in July to September 2026 and made 70% of its power. In April to June 2026 they earned about 75%.
- **The early data:** India's Central Electricity Authority counts each large plant's output every day.
- **The rule:** this quarter's plant total x last quarter's ratio of reported output to plant total.
- **The first check passed:** the slides from 2018 and 2026 both print output for each coal plant and for hydro as a whole.

## Scores

Counted quarters are the 17 that end outside 2020 to 2023: July 2018 to December 2019, and January 2024 to September 2026.

| Forecast | Wins | Our miss | Best simple forecast's miss |
|---|---|---|---|
| **Main rule, 17 counted quarters** | **8 of 17** | **4.3%** | **4.1%** |
| Main rule, last 8 | 3 of 8 | 4.9% | 5.6% |
| Main rule, first 6 (2018 to 2019) | 5 of 6 | 1.3% | 3.3% |
| Main rule, all quarters scored | 14 of 28 | 5.0% | 4.6% |
| Main rule, without January to June 2025 (Mahanadi arrives) | 8 of 15 | 3.9% | 3.8% |
| Side version: coal and hydro ratios kept apart | 10 of 17 (last 8: 5) | 2.7% | 4.1% |
| Side version: the same, with the half-covered plant held at last quarter's figure | 11 of 17 (last 8: 7) | 1.6% | 4.1% |
| Side version: last year's ratio | 5 of 14 | 6.2% | 4.0% |

- **Best simple forecast:** coal plants run at their average rate of the last four quarters, hydro at the average of the same quarter in the last two years, both times the capacity owned. It knows every purchase date. It was the hardest of 79 simple forecasts, including averages of three, four and six quarters with and without season and plant size.
- **Second grade** (against shorter rules that also use the plant report): skip. Using the average ratio of the last four quarters did slightly better, 4.2% against 4.3%.
- **No single quarter changes the verdict.** Taking out any one leaves the main rule at 6 to 8 wins.
- **Had either of the first two side versions been the main rule,** it would have been graded build with caution. The better one was one win short of the 70% bar. This was worked out after the scores.

## Why it failed

- **Ratnagiri.** Until 2021 the report covered all 1,200 megawatts of this coal plant. The file for December 2021 covers 300. The rest still counts in JSW's figure. The coal ratio jumped from about 0.91 to between 1.24 and 1.43, then settled near 1.1 once the large Mahanadi plant joined in 2025.
- **Season.** Hydro makes most of its power from June to September. With coal at about 1.3 and hydro at 0.99, the joint ratio swings with the monsoon, so last quarter's ratio is wrong each time the season turns. The misses show it: +10% and +11% in April to September 2024, then -10% in the next quarter.
- **It worked before that.** In 2018 and 2019 the main rule missed by 1.3%.

## Timing

- **Ready before the results:** each quarter-end file was last changed 1 to 9 days after the quarter. That was 16 to 45 days before the results (middle value 27), shown by the date the server gives for each file and the date on each set of slides.
- **Does the company say it first?** I found no monthly or early output notice in the 771 documents listed on its stock-exchange page, judged by title, or in one web search. The exchanges' own sites were not checked.

## What to do next

- **Do not build the main rule.**
- **The version worth watching** is the one that keeps coal and hydro apart and holds Ratnagiri at last quarter's figure. The 17 quarters are used up, so it needs new ones. Fix it now and score it on the next quarters as they come.
- **Next quarter:** October to December 2026. The plant file should be out by about 3 January 2027. JSW reported the same quarter on 23 January last year. No schedule was set up.

## Method and limits

- **Order of work (UTC, 26 December 2026):** rules and scorer 15:02, inputs 15:06, first score 15:08. Page layouts were read with the digits hidden until the rules were saved.
- **Bought plants** count from the first day JSW owned them: Mahanadi from 6 March 2025, Maruti (listed as Bandakhar) from 6 August 2026. The file of the day before gave the opening reading. Utkal shows no output before JSW bought it in December 2022. Kutehr and Tidong count from their first output.
- **Partly seen before the rules were fixed:** a search summary gave the whole group's output for April to June 2025. Without that quarter the main rule won 8 of 16 (3.9% against 3.7%).
- **Left out:** October to December 2017, which needs other files and was not needed to reach 12. January to March 2020 has no plant file.
- **Two early figures were not printed at the time in the form used** (April to June 2017 and 2021). They only feed the simple forecasts or the uncounted years.
- **Unverified:** the exact start date of Tidong, taken from a notice's title and file name.

## Sources and terms

- **Plant data:** Central Electricity Authority of India, daily generation report, npp.gov.in (no robots file; no terms page found). Quarter-end files were copied from `studies/c_adani_power`; two single days were downloaded.
- **Company slides:** jswenergy.in. Its terms: visitors "may not reproduce, copy, or redistribute content or code in any form without written permission from the Company except for purely personal uses." The owner ruled this is private use. The reported figures stay on this computer, and only scores are published.
- **The last two quarters** came from Quartr, [April to June 2026](https://web.quartr.com/m/documents/3874200) and [July to September 2026](https://web.quartr.com/m/documents/4275862). JSW's site keeps those slides on a file store whose robots address refused us (403), so nothing was downloaded from it.

**Files:** `frozen_choices.json`, `score.py`, `out_first.txt`, `scores.csv`, `misses.csv`, `checks.py`, `checks_output.txt`, `stations.py`, `extra.py`, `capacity.csv`.

Forecasts of a reported figure, not investment advice.
