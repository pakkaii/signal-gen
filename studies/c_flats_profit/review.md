# Independent review: gross profit of Lokum, Atal and Archicom from their counts of flats handed over

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Worked from files on disk; nothing was downloaded and Quartr was not used.*

## Verdict

| | First score | Review | |
|---|---|---|---|
| Three together | caution | **caution, agree** | 19 of 24 different quarters, 5 of the last 8 |
| Lokum | worth building, fragile | **caution, disagree** | the pass needs a target handed to the rivals |
| Atal | caution | **caution, agree** | 12 of 19 |
| Archicom | caution | **caution, agree** | 15 of 21, 4 of the last 8 |

## 1. How a rival lifted Lokum's word

The rival is chosen by its smallest average miss. "Target split as last year, else average of the last three" is the hardest on the second measure with or without the 2026 target. With the target it guessed 2026 worse than the plain average it replaced, so two quarters we had lost became wins: 20 of 24 instead of 18, and 7 of the last 8 instead of 5. The rival's average miss went up, from 145.5% to 150.2%.

- **The rule of this project:** something added to the rivals may lower a word, never raise it. Written out in `review_candidates.md` and committed (3439c23) before I scored anything of my own.
- **In fairness:** the tester added the target before the freeze, in good faith, and said openly what it did. The frozen score is not wrong. But anyone can ignore a target read in a headline, and against that person Lokum does not pass.
- **It would be thin anyway:** without the second or the third quarter of 2024 Lokum is at caution even with the target.
- **The pool does not depend on it.** Caution with and without both targets.

| Lowest of four | Frozen | No 2026 targets | With my forecasts | Both changes | Word |
|---|---|---|---|---|---|
| Lokum | pass | **caution** | pass | pass | caution |
| Atal | caution | caution | caution | caution | caution |
| Archicom | caution | caution | caution | caution | caution |
| Pool | **caution** | **caution** | pass | pass | caution |

My added forecasts would lift the pool to a pass (20 of 24, 7 of the last 8). That does not count, for the same reason.

## 2. One minute between commits, and what had been seen

- **Order holds.** Rules 04:51:20, input tables written 04:51:41, inputs committed 04:52:37, score 04:53:49 (UTC). File times agree. The scorer never changed.
- **A minute proves order, not innocence.** A trial run cannot be ruled out. It could hardly have helped: the formula was taken over whole from the revenue study.
- **Not blind.** Gross profit follows revenue closely, and both revenue results had been read. 15 of Atal's 19 quarters had been seen in some form. Lokum still won 12 of its 13 unseen quarters, and the pool 15 of 16.
- `results.md` now says this under "How solid it is", not only under "Slips".

## 3. Rebuild

- All 109 forecasts and 10,320 simple forecasts worked out again with my own code: no difference. Both measures, the pool in different quarters and leaving one quarter out also agree.
- All 143 gross profits read again from the saved tables, and all 143 revenues and results dates compared with the sister studies: no difference.
- No base figure was printed on or after the notice day.

## 4. Is the hardest rival really the hardest?

Close to it on the main measure, not on the second. I added about 100, listed first.

- **Lokum:** target, else the middle one of the last four quarters: 62.5% (named: 67.1%). On the second measure the lowest of the last four: 98% (named: 150%). We win 22 and 23 of 24. Lokum's profit swings from almost nothing to dozens of millions, so every guess without the count is poor. Of 196 forecasts, nine give caution, none skip.
- **Atal:** nothing harder than the named one. 89 of 191 give caution.
- **Archicom:** half flats sold earlier, half average of the last three: 33.9% (named: 34.7%). We win 11 of 21, just enough for caution. One of 200 gives skip.
- **Flats sold earlier for Lokum:** its own notices give them, though the draft said no table exists. They miss by 90%, or 79.5% mixed with the average of the last three.
- **Missing:** the same for Atal, and flats due to be finished.
- **Early profit estimates:** I read all saved headlines. Nothing more than the tester found: only Lokum's estimate for 2016, printed after the notice.

## 5. First prints

- **Read by eye:** 23 margins of Atal (2017 to 2022) and 12 margins or profits of Archicom (2017 to early 2026) in the saved pages. All agree with the table.
- **Gap the draft did not state:** none of Atal's is later than the third quarter of 2022. All of Atal's last eight counted quarters, with its worst miss, rest on the table alone. Now under "Not verified".
- **Lokum before 2022, partly settled:** operating profit on its own report pages as first printed agrees with the table in 42 quarters, all 24 counted ones among them. Only a shift between cost of sales and other costs could still hide.

## 6. The two targets missing in the revenue study

I ran private copies of that study's scorer and of its review with both targets added. **The claim holds.** Lokum: 23 (22) of 24, rival's miss 71.8% (158.5%). Atal's hardest named rival does not change (16 of 19); the harder mix found in that review moves from 24.4% to 25.5%, still 15 of 19 and 6 of the last 8. Both stay "worth building" with and without.

**Draft note for `studies/c_polish_flats/results.md`:**

> **Note, 28 December 2026:** two yearly targets of flats for 2026 were missing here as simple forecasts, Lokum's of 25 March 2026 and Atal's of 27 March 2026; both had been in the saved press lists. With them added, Lokum wins 23 (22) of 24 and Atal 16 of 19, and both stay "worth building".

**For the scoreboard too:** its rules say Lokum "gives no target for 2026". It does. The line set for October to December 2026 stays as fixed, but the reason given is wrong and needs a dated remark.

## 7. Private-use figures: clean before any push

- **e24c684, `frozen_choices.json`, line "targets_added":** both firms' 2026 targets as numbers. The file is still in the tree; I may not change frozen files.
- **11c7b48, `results.md`:** the same targets in three places, and Archicom's margin goal. Taken out of today's version; the old one stays in that commit.
- Nothing else: `requests_log.csv` holds article numbers only; the other files hold scores, dates, fingerprints and our own rates.
- After the clean-up the commit names in `results.md` and here need changing.

## Mistakes corrected in `results.md`

1. Lokum's word.
2. "The target was a poor guide in 2026": only when split as last year. Split evenly it helped a little.
3. The gap in Atal's checks, and what is now known about Lokum before 2022.
4. How blind the test was.

## Remaining doubts

- Atal's gross profit from 2024 on against first reports.
- The two 2026 targets were read in headlines only.
- Eight-quarter margins do as well as our four-quarter ones.

My list was not blind: I had read the draft and seen the forecasts by quarter before writing it.

Forecasts of a reported figure, not investment advice.
