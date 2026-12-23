# Do older games sell more when a new one comes out?

Tested 23 December 2026. Method fixed in `frozen_choices.json` and `events.csv` (commit 17c3d75) before measuring; one independent reviewer rewrote both parts.

**Answer: not as a rule.** Some launches lift the older games a lot, others replace them, and the typical sequel does nothing measurable. A sales forecast that weights new and old games differently does not pass for any of four companies, and the weights do not improve it reliably. No earlier verdict changes.

Terms. *Review*: a thumbs-up left on Steam by someone who owns the game, a rough stand-in for a copy bought. *Lift*: how much the older games' reviews rose against their level 4 to 12 months before the launch, after taking out the change in other games at least two years old. *Miss*: the average percentage error.

## Part A: lift in the older games

| Months around the launch, 21 sequels | Median lift | Above zero |
|---|---|---|
| 3 months before | +16% | 15 |
| Launch month and next 2 | **-5%** | 10 |
| The 3 months after that | -25% | |

The bar was a median of at least 25%, 70% of launches above zero and at most a 5% chance of luck. Result: -5%, 48%, and random dates did as well 88% of the time. The extra older-game reviews were at least 5% of the company's reviews in 2 of 21 launches (Frostpunk 2 and Subnautica 2).

- **Lifted:** Subnautica 2 +207%, Frostpunk 2 +133%, Far Cry 5 +91%.
- **Replaced:** Ghost Recon Breakpoint -44%, Crusader Kings III -42%, Europa Universalis V -41%, Assassin's Creed Odyssey -41%, Cities: Skylines II -38%.
- **The Witcher 3 (May 2015), the example behind this test, does show it.** Positive reviews of The Witcher 1 and 2 went from 178 and 306 in April to 595 and 986 in May, and were back near normal by August. Over the three months the extra reviews were about 13% of all three games' reviews. It is not in the 21 because only 2 other old games were available to compare with; against those two the lift is about 40%.
- **Shows and expansions, one company, not judged by the rules:** Cyberpunk: Edgerunners +159%, The Witcher season 1 +99%, Phantom Liberty +73%, The Witcher 3's free upgrade +66%, season 2 +22%, season 4 -5%, season 3 -33%. A free upgrade can bring reviews from people who already own the game. Season 1 also overlaps Steam's autumn and winter sales, though the comparison games take out part of that.
- **The rise before a launch** (+16%) looked unusual against random dates (1.5% chance, measured before the correction below), but it was one of three windows and was not the one fixed as the test. It is a lead, not a finding.

Other choices give medians from -17% to +19%; none reaches 25%. Dating the late Ubisoft games by their Steam arrival gives the +19%.

## Part B: forecasting sales

Signal: the quarter's positive reviews, weighted 1.0 for games up to 2 months old, 0.7 to 11 months, 0.4 to 35 months, 0.2 after that, times the last four quarters' revenue per weighted review. The benchmark is the hardest of five simple forecasts.

| Company | Won outside 2020 to 2023 | Our miss | Benchmark's miss | Last 8 | Miss without weights | Verdict |
|---|---|---|---|---|---|---|
| CD Projekt | 9 of 18 | 25.5% | 35.7% | 7 of 8 | 25.7% | Caution, exactly at the line |
| 11 bit | 14 of 22 | 33.9% | 45.2% | 6 of 8 | 29.3% | Caution |
| Paradox | 10 of 23 | 32.7% | 18.4% | 6 of 8 | 26.2% | Fail |
| Ubisoft | 10 of 21 | 47.1% | 32.1% | 5 of 8 | 61.8% | Fail |

CD Projekt's result comes from its last 8 quarters, which earlier tests had already used; in the 10 before them it won 2 (miss 33.2% against 15.4%). The weights helped only Ubisoft.

## Corrections after the review

- **Comparison games.** Three games from the same series (Thronebreaker, GWENT, Surviving the Aftermath) had been left in the comparison group. `lift.py --corrected` removes them; the figures above are the corrected ones (`lift_corrected.csv`). The first run gave a sequel median of -2% (`lift_first_run.txt`).
- **At least 5 comparison games** was required in the code but not written in the frozen file. It drops The Witcher 3, Assassin's Creed Syndicate and Far Cry Primal. With them: 24 launches, median -1.6%.
- **Benchmark.** The code chose it outside 2020 to 2023; the frozen text did not say so. Read literally, two companies get a different benchmark and the same verdict.
- Two small slips that change nothing: Far Cry New Dawn's size should be 0.8%, not 0.7%, and Children of Morta's age starts too early.

## What this cannot show

- Reviews are not sales. Console and Ubisoft-store sales are not seen, and price cuts on old games around a launch are not separated out.
- Dates marked "from memory" in `events.csv` were not confirmed from a source.
- Six Ubisoft sequels reached Steam up to four years late, so their launch month on Steam shows only the older games.

## Next, if wanted

Shows and big expansions are the better lead, but five shows from one company are too few to judge. *Cyberpunk: Edgerunners 2* (20 October 2026) is a fresh case: Cyberpunk 2077 got 15,227 positive reviews in October against 5,969 in September. A free game update came out two days after the show, so the two effects cannot be separated. CD Projekt's October to December figure will show whether sales followed.
