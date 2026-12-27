# Independent review: Eternit's asbestos export revenue

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded and no Quartr call was made.*

## Verdict

**Build with caution. I agree with the word, but not only for the tester's reason.** The first score reaches "worth building" with nothing to spare, and one more lost quarter would undo it. I also found a plain simple forecast that nobody had named. Ours beats it in 63% of quarters, where a pass needs 70%.

| | Rival | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| First score | year ago x latest growth | 9.43% | 17.91% | 20 of 27 | 5 | worth building, held at caution |
| **After review, grade A** | middle of last quarter, a year ago, and year ago x latest growth | 9.43% | 15.36% | 17 of 27 | 5 | **build with caution** |
| Grade B, our extra steps | year ago x growth of customs reais | 9.43% | 10.02% | 11 of 27 | 3 | skip |

**For a newcomer:** Brazil's customs office shows the money earned by the only asbestos mine about a month before the company does, and that beats guessing from past figures. But since 2024 the gain has been small, and the record is too thin at the edge to trust fully.

## 1. Rebuild

My own code gives the same score: 20 of 27, 9.43% against 17.91%, 5 of the last 8.

- **Revenue:** I read all 38 counted and recent figures again from the releases (16 for 2015 to 2018, 22 since April 2021). No difference. In 20 of the 22 newer releases an earlier quarter stands beside the new one and agrees with what that release had printed. I looked at one chart as a picture (July to September 2018) to be sure that the export bar was the one read. January to March 2023 is not in the text of its own release, only in later ones. It is not a counted quarter, but it feeds the forecast for January to March 2024.
- **Is "Mercado Externo" the same as the chrysotile segment? Yes, exactly.** The segment notes in the audited accounts put every export of the group in the chrysotile column in 2015, 2017, 2018, 2020, 2024 and 2025. Four quarters add up to those totals within 0.03 million reais. The frozen file had said "nearly".
- **Customs:** all 149 months of dollars and kilos match the raw answers. The only row from another town is one kilo. The exchange rates match the central bank's file.

## 2. Order of work

- Rules 00:07:34, revenue 00:09:03, customs 00:10:07, score 00:11:10 (local time, 28 December). The scorer and the rules are the same files in every commit.
- **The crash fix touched no deciding number.** Without line endings, the two scorers differ in a comment and one condition in a table for information. I ran the first scorer again: same output, same crash. The corrected output begins with the same 211 lines.
- **What the files cannot prove.** The text of the releases was made within five seconds of the rules commit, and 50 revenue figures stood typed 70 seconds later. That is fast. Nothing contradicts the tester's account, but it rests on their word.
- **Not blind on volume.** The tester knew all tonnes. The older study had already scored a four-quarter ratio (9.9%) and "year ago x customs growth" (10.0%) for tonnes on these same quarters. So no quarter is wholly unseen, and the choice of formula was informed by them.

| Quarters | Won | Ours against hardest |
|---|---|---|
| Without the two whose revenue was seen | 18 of 25, 5 of last 8 | 9.2% against 17.4% |
| Also without those that use them (ends June 2025) | 17 of 22, 5 of last 8 | 7.5% against 15.8% |

## 3. Timing and revisions

- **If the file came out on the 15th,** the shortest lead is 21 days and the usual one 27. On the 22nd it would be 14. The limit is 5, so every counted quarter is safe.
- All 27 release dates stand in the releases. Only for January to March 2018 was the quarter before not yet out on the 8th, and it is dated 28 April for that reason.
- If the third month were missing altogether (first two x 1.5): 12.2%, 19 of 27.
- **Revisions cannot be measured from our files.** I compared every Comex Stat answer in the project. All were saved between 21 November and 27 December 2026, and no row was saved both before and after the update of 4 December.
- So I asked how wrong first prints would have to be. Last month 10% too low: 9.9%, 19 of 27. All three months 10% too low: 13.0%, 14 of 27. Random errors of 5%: a full pass in only a quarter of tries, never skip. The verdict word is safe; a pass would not be.

## 4. Missing rivals

The list (`review_candidates.md`, 1bcfa6d) was committed before I scored it. I had seen the tester's eight later mixes, not the one that decides.

- **Middle of three:** 15.4%, 17 of 27. With one win more it would still be caution.
- **Exchange rate:** the ten frozen forecasts from past revenue had it. Half of the rate changes no word for the hardest one (17.5%, 19 of 27).
- **Tonnes year ago x latest growth x last price x rate:** 17.4%, 18 of 27. The older study had it as a hard one, and it was left out here.
- **Company's plan:** the growth reading for 2025 misses by 18.5% over four quarters, ours by 14.5%.
- **Company statements on price:** the releases say after the fact which way the dollar price moved. I found no price or revenue forecast in them. Results calls were not searched.
- Of 54 forecasts that exist for all quarters, 20 give caution, none skip. The fewest wins are 16.

## 5. The one-flip rule

It is applied as elsewhere. The protocol says to hold a pass at caution if one flipped period fails a bar, and this study froze that rule beforehand.

- **Develia** had 14 of 19 and 5 of the last 8, and was lowered to caution. This is the same case.
- **Lokum, Atal and Toho's cinemas** keep "worth building" because each survives a flipped win.
- The pass here is thinner than the draft said. The frozen rules also apply the bar against "last quarter x season of two years" on 26 quarters. Ours won 19 there, so a flipped win **anywhere** fails it.

## 6. Robustness

| Quarters | Hardest there | Won | Ours against it | Word |
|---|---|---|---|---|
| 2015 to 2018 | last quarter | 11 of 16 | 6.7% against 12.4% | caution |
| Same, against the frozen hardest | year ago x growth | 13 of 16 | 6.7% against 18.7% | worth building |
| Since 2024 | year ago x growth, with the rate | 6 of 11 | 13.4% against 13.9% | too few |
| Without the two biggest gains | year ago x growth, with the rate | 16 of 25 | 10.1% against 14.5% | caution |
| One quarter left out | chosen anew each time | | | 11 pass, 16 caution |

The mean gain is 8.5 points (standard error 3.5). Since 2024 it is 3.4 (standard error 4.1), which could be chance.

## 7. How much do the dollars add?

**Little, and nothing since 2024.** The draft's "old tonnes rule" moved past revenue by the growth in kilos and left out the exchange rate. The fair version is the older study's tonnes x last quarter's dollar price x the new rate.

| | 27 quarters | Since 2024 |
|---|---|---|
| Ours, customs dollars | 9.4% | 13.4% |
| Older study's tonnes, turned into money | 10.9% | **12.3%** |
| Our formula on kilos | 12.0% | 13.7% |
| Last quarter x growth of kilos | 15.9% | 17.5% |

I thought of the second line after the first run, so it is for information.

## 8. The Supreme Court case

The accounts for July to September 2026 say that the court struck down the state law in September, and that the effect is suspended until it sets a closing date. The mine may work until then. For use:

- Check the case before each forecast.
- Do not use the formula for a quarter in which the mine stops. In January to March 2019 it was 54% too high.
- The signal has an end date nobody knows yet. That limits what it is worth building.

## Corrected in results.md

Verdict reasons, the second rival, the fair tonnes comparison, the identity of the two revenue lines, 2015 to 2018 against its own hardest rival, the later release day, what the order of work can prove, and the court wording.

## Source rules

- Customs amounts are committed unchanged with credit. An earlier study noted the terms as Creative Commons BY-ND.
- `revenue.csv` and the output files show Eternit's figures quarter by quarter, as `studies/c_eternit/figures.csv`, already published, does. The company's terms say its content belongs to it and contain no ban on copying figures. The main session should confirm that this is wanted before pushing.
- Releases and page pictures stay in `data/`. I found no personal details or local paths.

## Not confirmed

That no revenue was seen early; the customs release days before November 2026; the size of revisions; what managers said on calls; the results date of 2 March 2027.

I read the tester's results before writing my code, so the rebuild is separate but not blind.

*Forecasts of a reported figure, not investment advice.*
