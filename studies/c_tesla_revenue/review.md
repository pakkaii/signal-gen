# Independent review: Tesla car revenue from its delivery notice

*27 December 2026. Numbers from `review.py`, printed in `out_review.txt`.*

## Verdict

**Build with caution. I agree with the word, not with all of the numbers.** 17 of 29 quarters won, our average miss 6.6% against 8.6% for the hardest simple forecast, all of the last 8 won.

**Why, in two sentences.** Tesla says how many cars it delivered about three to four weeks before it says what it earned, and multiplying last quarter's revenue by the change in cars came about a quarter closer than the best guess made without the notice. But we were the closer one in only 59% of the quarters, below the 70% needed for "worth building", and nearly all of the advantage comes from the years since 2018.

**How much is bookkeeping:** nearly all. The change in the number of cars explains about 90% of the change in car revenue. What the test adds is only that revenue per car moves little enough from one quarter to the next.

**Grade B, beside it (own shorter forms):** skip. Moving revenue by half the change in cars misses by 8.3%; we win 14 of 29 and 5 of the last 8. It does not change the verdict. The half version still misses by more on average, so the full formula stays the one to use.

## What changed

| 29 counted quarters | Hardest opponent | Won | Our miss | Its miss | Word |
|---|---|---|---|---|---|
| First score, 22 opponents | outlook by season, else average of four | 18 | 6.64% | 8.88% | caution |
| With my 20 added | the same, Model S and X counted double | 17 | 6.64% | 8.81% | caution |
| **And Q4 2019 read correctly (the verdict)** | **the same** | **17** | **6.64%** | **8.58%** | **caution** |
| And a spoken remark of 2024 (information) | the same, else half last quarter, half year ago | 15 | 6.64% | 8.87% | caution; skip with one win flipped |

I committed my list (`review_candidates.md`, 1dc5302) before scoring it. I had already seen the tester's table, so it is not blind.

- **Weighted outlook with the other fallbacks: missing, and the hardest.** The frozen list doubled Model S and X in the outlook, and it had three fallbacks for quarters without an outlook. It never joined the two, except with "last quarter".
- **The 2015 dollar outlook changes nothing.** The letter of 11 February 2015 expects 4.8 billion dollars for 2015; 4.05 billion came. In 2015 it misses by 7%, 1%, 8% and 28% when spread by Tesla's own delivery numbers, and by 34% to 60% when spread evenly. Best reading: 8.64% over all quarters.
- **Q4 2019 was read too low.** The deck of October 2019 says "We are highly confident in exceeding 360,000 deliveries this year". With 255,200 done that is at least 104,800. The tester used 97,000. The opponent's miss that quarter falls from 15.9% to 9.2%.
- **Not scored, and probably the hardest of all:** the average of analysts' delivery estimates that Tesla itself has posted lately. I know of it from memory only; tesla.com refuses scripts. If it is good, the picture since 2024 could look less strong.

**The caution is thin.** The next hardest opponent, 0.04 points behind, leaves us 15 of 29. One flipped win there is a skip. No single opponent of the 42 gives a skip as the results stand.

## Rebuilt

- **Counts:** all 36 notices read again by my own reader. All agree with the study.
- **Revenue:** 18 figures read at the source in Quartr: the four quarters of 2015, and Q2 2023 to Q3 2026. All agree. Of these, 15 are counted quarters; the others serve as past values. The 14 counted figures of 2016 to 2019 were not opened by me.
- **Total revenue:** 39 quarters agree with data.sec.gov.
- **Score:** 18 of 29, 6.64% against 8.88%, last eight 8. The same as `out_first.txt`, as are both side versions I rebuilt (S1, S2) and grade B. I did not rebuild S3.

## Order

Rules 7e91150 (14:47:10 UTC), inputs fe37f36 (14:51:42), first score 74c1d5f (14:54:17). The scorer, the frozen file and the first output have not changed since, and running the scorer again gives the same output.

- **Not mentioned in the draft:** a file with Tesla's total revenue for every quarter was copied into the data folder at 14:45:03, two minutes before the rules. An earlier scout had fetched it. Nothing shows it was opened. Together with the tester's open statement that they remember the figures, this means the order does not prove much. The formula has nothing fitted, which is the real protection.
- **Invented times:** four rows in the first log said 15:10 to 15:11, after the commit that holds them. All four were replaced by honest ranges in the inputs commit. I found no invented time in any file today. They remain in git history, and `results.md` says so plainly.

## Timing

- The notice was filed before the results in all 31 quarters: 16 days at least, 26 in the middle, 50 at most. All release dates match a results filing in the SEC list.
- **Corrected notices:** only one, on 7 July 2017. It adds cars in transit; the deliveries are the same.
- **Counts corrected later in the results letters** (10,045 for 10,030; 11,532 for 11,507; 11,603 for 11,580; 17,478 for 17,400): using them as the base moves our miss by 0.41 points at most, and changes no win.

## Quarters left out and lease accounting

- **Both exclusions were fixed beforehand and did not help us.** With Q3 2016 back: 17 of 30. With Q1 2018 back: 19 of 30. With both: 18 of 31. All caution.
- **Q3 2016** is the weaker reason: the break was smaller than assumed. **Q1 2018** (new revenue rule, past not restated) is sound.
- **Before 2018** cars sold with a buy-back promise were booked over years, and their share kept moving. That hurts us, not the opponent. For 2015 I added the postponed revenue back: our misses fall from 9%, 17%, 4% and 15% to 1%, 8%, 3% and 6%. This is information only; the target was fixed as the printed line.

## Robustness

The hardest opponent is picked again each time.

| Quarters | Won | Our miss | Opponent | Word |
|---|---|---|---|---|
| 2015 to 2019 (18) | 7 | 8.6% | 7.9% | skip |
| 2018 to 2019 and 2024 on (18) | 13 | 5.2% | 9.8% | caution; the pass breaks with one win |
| 2024 on (11) | 10 | 3.4% | 9.1% | too few |
| Without our two best (Q1 2019, Q1 2024) | 15 of 27 | 6.4% | 7.2% | caution, barely: 10.4% smaller, 10% needed |
| One win flipped | 16 of 29 | 6.6% | 8.6% | caution |
| Any one quarter left out | 14 to 18 of 28 | | | caution, all 29 times |
| Quarters where Tesla had given a number (20) | 9 | 8.3% | 8.6% | skip |
| Quarters where it had not (9) | 8 | 2.9% | 8.6% | too few |

Mean gain: 1.9 points with a standard error of 1.4, so luck is not ruled out.

## Corrected in results.md

The verdict numbers and the opponent; how thin it is; the 2015 dollar outlook; the Q4 2019 outlook and the claim that all readings used were "the harder ones for us"; the spoken remark of April 2024; the revenue file copied before the rules; the analysts' average posted by Tesla. The first score stays beside the new one.

## Not confirmed

Revenue of 2016 to 2019 at the source; what the tester had opened before the rules; the analysts' average; list prices; the date of the next notice.

## My own slips

I read the tester's code and results before writing mine, so the rebuild is separate but not blind. In my first run one of the two "mixture" forecasts was built wrongly; it is information only and was corrected. One Quartr search was refused as too long and sent again with shorter wording.

Forecasts of a reported figure, not investment advice.
