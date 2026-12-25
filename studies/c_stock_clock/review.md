# Independent review of the stock clock pool (26 December 2026)

**Agree: skip.** My own program gives the same result: average miss 2.41 points against 1.78, 86 of 228 periods won, no firm ahead, no price story ahead. No invented figure and no invented link was found.

## 1. The links and figures typed for Russel

- **Git.** The first commit that holds any Quartr link is 5f9f75f. The 33 different document links in it are the same in every later commit. No unfinished or abandoned file in git holds a Russel link either.
- **Every link is real.** I checked all 33 against Quartr. The seven links to releases of January 2018 to September 2019 and the one of December 2019 name the right release. The other 25 are page links: Quartr returned each for the right quarter and for the page with sales and cost.
- **Not checked:** what the eight made-up links looked like. They left no trace in git, so the tester's account of them rests on the tester.
- **Figures.** I opened the releases of 16 quarters, nine of them counted. Sales, cost and stock agree with the file in all 16. Comparison columns and part-year totals in those papers confirm sales and cost of 15 more. That covers every counted quarter and every quarter their forecasts start from.
- **Four quarters rest on year totals only:** the second and third of 2021 and of 2022. Their sales and cost add up to the printed year totals. None is counted. Stock was checked only for quarters whose balance sheet I saw.
- **Release days** agree with Quartr's filing days from April to June 2019 on. For the five quarters before that Quartr's list gave me none, so the day before the call is an inference, as the tester says.
- **First printed.** The file takes January to March 2022 and October to December 2022 from the column printed a year later. I opened the first prints: the same numbers.

## 2. Other firms

- **Four US firms:** all 237 quarters found again in the saved SEC files with my own search, as a quarter or as year less nine months.
- **Five Hong Kong firms:** in 129 of the 134 papers used, sales, cost and stock stand on a line with the right label. The other five (Jiangnan) use a coded font. I looked at two of those as pictures: correct. Both papers behind the largest single loss (Jiangnan, second half of 2016) are among those checked. All 134 papers are in the request log.
- **Prices:** all 2,163 values rebuilt from the World Bank, Statistics Canada and ECB files. They agree.

## 3. Points asked

| Question | Answer |
|---|---|
| Own rebuild | Same misses, wins and rivals for all ten firms (`out_review.txt`). |
| Rules before margins? | Yes by git: rule, members, rivals and scorer at 04:58:08, first results paper for the figures at 04:58:34, inputs 05:26:50, score 05:28:26. But files that hold margins were already on the disk (see mistakes 2). |
| Two second halves left out | Neutral. Formed anyway: 2.51 against 1.96. On one basis, with the first half as restated later: 2.36 against 1.73. Skip each time. The rule was added after the margins were seen, but before any score. |
| Share of cost | No share changes the verdict. All eight guesses from 0 to 1: best miss 2.05, still behind. Even the best share for each firm, picked afterwards: 2.05 against 1.79, one firm of ten ahead (Russel). |
| Wins by story | Steel 14 of 50, copper 7 of 40, coffee 15 of 39, gold 15 of 39, cotton 13 of 43, lead 6 of 17. As reported. |
| Private or Hong Kong tables in git | None. I searched all five commits for 752 Hong Kong figures: no match. The data folder is not tracked. |
| Guidance | The sentence was too mild (mistake 1). |

Leaving out any firm, story, year, quarter or single period gives skip every time. A harder simple forecast exists: half last period, half the hardest rival (1.71).

## 4. Mistakes found

1. **Profit alerts were not mentioned.** The Hong Kong firms printed a profit alert before the results in 45 of 72 counted half-years, and by the forecast date in 15. The titles were in the tester's own download. I opened three: none gives a margin, two say which way it went. Such alerts can only make the test harder to pass. Corrected in results.md.
2. **"Before any margin was collected" needs a limit.** SEC files with margins and 16 Hong Kong papers were on the disk before the rules were fixed. The scripts read only stock and cost, or hid the digits near words on margin and sales. Added to results.md.
3. **A small slip in `score.py`.** Copper and gold prices in dollars are whole numbers in the file, so the stock cost of Houston Wire and Envela is cut to whole dollars each month. It moves a forecast by 0.05 points at most and no win of the main formula. One win of side version C differs (97, not 98). Score.py is frozen and was left alone.
4. **Two member checks were never done.** Russel's stock method was "from memory; to be checked". Its releases say it reports under IFRS, which to my knowledge does not allow LIFO. Coffee Holding's SEC data show gains and losses on commodity contracts throughout, and how much of its stock is hedged was not checked. Noted in results.md.
5. **Inputs and score are 96 seconds apart.** They are separate commits, but git cannot prove that nobody ran the score earlier.

## 5. Remaining doubts

- For 46 of the 141 counted US quarters the release day is the filing day. An earlier press release would shorten the lead.
- Company guidance is still not searched. Russel says in words where margins are heading (its February 2026 release does).
- Steel prices are today's version of the index.

## Access

20 Quartr calls, one at a time, none refused. Four requests to the Hong Kong exchange (its robots address answers 404; permission as reported by the owner). They are in the request log. I did not read the exchange's terms again.
