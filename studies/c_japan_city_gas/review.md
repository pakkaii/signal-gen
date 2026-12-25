# Independent review: Osaka Gas's lag profit

**26 December 2026. Agree: skip.** I rebuilt the score with my own code (`review.py`, output `out_review.txt`). All 62 forecasts match the first score. Five statements in `results.md` were wrong or incomplete and are corrected there.

## What I would record

Skip. Against the hardest simple forecast our average miss is 3.3 billion yen against 3.5 (7 percent smaller, 10 needed), 26 of 46 won. By the study's own date rule it should be 45 quarters: 3.2 against 3.5, 25 won, also 7 percent.

## Which rival decides

`frozen_choices.json` was committed before the figures and never changed. It names "price change, delay and slope fitted" and says of the hardest forecast: "It decides." It makes no exception for a rival that uses our own price data. So the word is **skip**.

| Rivals allowed | Hardest | Its miss | Ours | Won | Word |
|---|---|---|---|---|---|
| All named (decides) | price change, learned | 3.5 | 3.3 | 26 of 46 | skip |
| None that uses customs gas prices | company's lag forecast, updated for oil and yen | 4.4 | 3.3 | 25 of 46 | build with caution |

The second row may be quoted only as information, beside the first and never as the verdict. Suggested words: "against the company's own forecast updated for oil and yen, 25 percent closer, but only 25 of 46 won". Do not call that rival "without customs data": it uses the customs price of crude oil. With World Bank Dubai oil instead it misses by 5.0 to 5.3.

## Checks

- **Figures.** All 66 lag figures, volumes and oil and yen effects were compared with the text of the company's documents: no error. I also checked the yearly lag forecasts and oil and yen assumptions the rival uses. The 2021 to 2026 gas-only figures were read line by line. Two slide files corrected in October 2026 were compared with older copies on Quartr ([October 2025](https://web.quartr.com/m/sources/s73379368439), [February 2026](https://web.quartr.com/m/sources/s50233396327)): the lag is the same. All 66 release dates are in the company's own list. All 62 customs notice dates were read again.
- **Crash.** The version before the fix stops with an error before printing anything; I ran it. The fix is one condition on one line. The quarters it skips had at most 7 earlier figures and could not count.
- **Order.** Company choice 04:04, rules 04:24, figures 04:32:04, score 04:32:16. The documents were on disk before the rules, read with digits hidden; only the tester's word supports that. Twelve seconds between figures and score is too short, but the version then committed could not have printed a score.
- **Company choice.** The rule and the counts were committed together, so I cannot show the rule came first. Both came before any figure was committed. Tokyo Gas's count holds. Shizuoka Gas's was too low (mistake 5), but Osaka Gas still has the most, so the choice stands.

## Mistakes found

1. **One quarter should not count.** October to December 2013: customs notice 27 January 2014, results 28 January. The frozen rule drops a quarter whose results come on or before the day after the notice; `score.py` never applied it. Verdict unchanged.
2. **First-printed gas prices do exist.** `results.md` said they are not kept. The Customs site still has the first files for September 2026 and March 2025 (March 2024 is gone).
3. **Wrong profit figure.** `checks.py` uses 993 for the year to March 2014. That is operating profit; ordinary profit was 1,060. The side claim becomes 8.0 against 12.2 billion yen, 26 of 33 (was 7.8, 12.4, 27).
4. **Terms** were linked but not quoted, and the owner's ruling was not mentioned.
5. **Shizuoka Gas's count.** The tester wrote about 15 quarters, from 2019. The saved page lists quarterly sheets from January 2016, so up to 27. Osaka Gas had at least 38.

## Revised customs prices

- 43 of the 62 notices print the first growth rate of LNG import value. Against today's file the usual change is 0.07 percent, nine in ten are under 0.62, the largest is 1.06 (March 2015).
- Price per tonne, first print to today: September 2026 0.01 percent, March 2025 0.24. October 2026, second print to today: 0.15.
- With the last month set back to its first value: 7.1 percent, 26 won, skip. With random revisions of the size seen, 2,000 tries: 5.9 to 8.5 percent, never 10. **Revisions cannot move the verdict.** Tonnes are not in the notices, so older prices are only partly checked.

## Harder rivals nobody named

Looked at after the score, so they can only confirm the skip.

| Rival | Miss | Ours | We won |
|---|---|---|---|
| Average of price change and the company's updated forecast | 2.7 | 3.3 | 18 of 46 |
| Company's updated forecast in January to March, price change otherwise | 3.0 | 3.3 | 23 of 46 |
| Price change times last year's volume | 3.3 | 3.3 | 26 of 46 |
| Company's lag forecast less what is booked, usual share, updated | 4.1 | 3.3 | 27 of 46 |
| Average of the last four quarters (was named) | 8.0 | 3.3 | 39 of 46 |

The first two beat us. The yearly profit forecast does not separate the lag, so I scored it on whole profit only: miss 9.8 to 11.5 against our 8.0, ours closer in 18 to 21 of 33.

## Fragility, whole rule each time

- Any one quarter out: skip 46 of 46 times (4.4 to 9.0 percent). Any fiscal year out: skip 13 of 13 (3.8 to 9.3).
- Any two quarters out: skip in 1,028 of 1,035 cases, caution in 7.
- Seven nearby versions of the formula: all skip. The best, using the last 12 quarters, reaches 9.9 percent.
- The "caution" against the company's forecast also holds each time, but without fiscal 2025 it stands on exactly 21 of 42.

## Terms and access

- **www.daigasgroup.com:** no robots file (404). The [terms](https://www.daigasgroup.com/policy/) were fetched at 19:57:35 UTC and the first company file at 20:01:02, so they came first. They bar use, including copying and distribution, without permission, except "個人的な利用" (personal use) or where copyright law allows. No ban on scripts. This falls under the owner's private-use ruling of 25 December.
- **To decide before pushing:** under that ruling a publisher's tables stay local. `lag.csv`, `make_lag.py`, `out_first.txt` and the profit list in `checks.py` hold more than 500 typed company figures in git. The Yamato study kept such inputs local. Nothing here is pushed yet. I left them alone.
- **Refused sites:** nothing from www.osakagas.co.jp, home.osakagas.co.jp or www.enecho.meti.go.jp is used by any script or was ever committed. Two saved pages of home.osakagas.co.jp sit in the ignored `data` folder and can be deleted. The log lists the requests; the slips are disclosed.
- **My own access:** five requests to www.customs.go.jp (robots, four data files, one of them 404), three Quartr calls, one at a time. None refused.

## Remaining doubts

One company, one price story. The digits-hidden reading cannot be proved. January to March stays weak: the company's own forecast is better there.
