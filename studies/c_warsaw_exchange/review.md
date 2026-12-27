# Independent review: Warsaw Stock Exchange, share and commodity fees

*28 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded and no site was asked for anything.*

## Verdicts

- **Share trading revenue: build with caution. I disagree with the draft's "worth building".** The value traded, printed in the first days of the next month, puts this revenue within about 3%, while the best forecast without it misses by 8%. But that forecast was still closer in 7 of 23 quarters, so our rule won 16 of 23 (69.6%), just under the 70% a pass needs.
- **Commodity trading and settlement revenue: skip. I agree.** The rule missed by 10.6%, more than a plain average of the last four quarters (7.9%), and won 11 of 23. The early error comes from one line, green certificates, where volume did not track fees.

| Shares, 23 counted quarters | Our miss | Rival's miss | Won | Last 8 | Word |
|---|---|---|---|---|---|
| **The verdict:** hardest forecast of both lists (below) | 2.75% | 7.91% | 16 | 7 | **build with caution** |
| Draft: hardest forecast of the frozen list | 2.75% | 8.91% | 19 | 8 | worth building |
| Second grade: plain one-for-one form of our own rule | 2.75% | 2.33% | 8 | 1 | skip |

**How much is bookkeeping: nearly all.** From one quarter to the next, trading moved by 11.5% on average and revenue per zloty traded by only 2.3%. The exchange prints the zlotys and we multiply by last quarter's fee.

## What lowered the verdict

The frozen list lacked one step: **how busy the last month before the quarter was.** If December was livelier than October to December on average, January to March starts from a higher level. The file with December in it is out before the forecast is made.

- The rival: last quarter's revenue, moved by three quarters of the change in three things: that last-month pace, the number of trading days, and the share index. It misses by 7.91%, less than any forecast in the frozen list.
- I put it on my list, and wrote that a lower word would stand, before scoring anything (`review_candidates.md`, commit a96f9fc).
- **It does not stand alone.** The average of the last two quarters, each moved by days and index at three quarters, uses no trading figure of any kind. It misses by 8.73%, also less than the draft's hardest, and our rule beats it in 15 of 23: caution again.
- **One win more would not be enough.** With 17 wins the frozen one-flip rule still says caution. A pass needs 18.

**The case against my reading, stated fairly.** I added 22 rivals, and with so many, one may do well by luck. Five of the 39 forecasts give caution and 34 give a pass. With other fractions than the 0.75 used throughout, the new rival loses more often: our rule then wins 17 to 22, except at 0.80 (16). So this is a narrow miss of the 70% line. The smaller miss is not in doubt: 5.2 points better on average, standard error 1.4.

## Is turnover the signal, or a fact everybody knows?

It is the signal. Point 3 of `TEST_BRIEF_R11.md`, written before this test, says "money traded on an exchange, is a signal"; the owner's decision is about published *prices*. The Hong Kong exchange test treated its own turnover the same way. That test did not give its rivals an index step, so this one is stricter. **Deutsche Boerse and Japan Securities Finance were only ever ideas: no test of either exists in the project.**

Under the other reading, turnover would be free because others print it daily too. The rival would then be the one-for-one form, and shares would be **skip** (8 of 23).

## What I checked

1. **Both scores rebuilt with own code.** All 39 quarters of both lines match `out_first.txt`, for our rule and for the hardest rival.
2. **Volumes.** My own reader gives the same 473 entries. I typed 47 trading figures from the periodic reports; 39 agree to the last digit and 8 differ by less than 1% (rounding, 2016 restated a little, certificates). January to March 2024, built from the April file, equals what the exchange printed a year later.
3. **Revenue.** I re-read 22 of 23 quarters for shares, commodity trading and settlement from papers on disk. All equal the workbook.
   - **The draft was wrong that four fourth quarters rest on the workbook alone.** The next first-quarter reports print the fourth quarters of 2017 and 2018, and the 2018 and 2019 annual reports carry the line. Only **the fourth quarter of 2025** has no paper.
   - **The workbook is not a first print.** It is a living file, last changed in November 2026. Without that quarter and the next one, which builds on it, shares stay at caution (14 of 21).
   - January to March and July to September 2024 come from the comparison columns of the 2025 reports, which are headed "restated". Their own reports on disk have no split by line. The half-year and nine-month totals agree.
4. **Order.** Rules and scorer did not change after 9bb3414, the first output never changed. The files arrived after that commit. Inputs and score are 88 seconds apart, so the files cannot prove that nobody looked in between. Without the six quarters seen beforehand, shares won 16 of 17 on the frozen list and 11 of 17 against the new rival (caution).
5. **Timing.** 20 of 23 are proven at least 5 days ahead, not 19: the April 2024 file was out on 2 May, 14 days before the results. The other 19 were out 18 to 95 days before. January to September 2017 cannot be proven; without them shares won 14 of 20, caution.
6. **Broken downloads.** 30 answers broke off, on 18 files; 11 arrived whole later, 7 never. Each later file has exactly the size announced when it broke off, all 66 fingerprints match, every spreadsheet opens and every PDF has its end mark. **No broken file feeds a figure.** 8 requests went out after the refusal at 16:10 UTC, the last at 16:15:35.
7. **Fees.** The two fee decisions on disk (1616/2025 and 473/2026) only set *listing* fees of exchange-traded funds to zero. Neither touches the fee on share trading, and the 2026 accounts on disk mention no cut. The draft's "reportedly cut" rests on search summaries. The two decisions that may matter (1617/2025, 1777/2026) never arrived. Revenue per zloty fell by 2.9% over the last four quarters: a drift, no break. **2027 is open.**
8. **Private tables.** No committed file, now or in this folder's history, holds a volume or revenue figure by period. The figures I typed are in `data/`.

## Robustness, shares

| Part of the record | Frozen hardest | New hardest |
|---|---|---|
| 2017 to 2019 (2016 is only a base year) | 8 of 12, caution | 7 of 12, caution |
| Since 2024 | 11 of 11, too few to grade | 9 of 11, too few to grade |
| Each quarter left out in turn | worth building, 23 times | caution, 23 times |
| One win lost | 18 of 23, worth building | 15 of 23, caution |
| Wins lost before the word changes | 3 | 5 (to skip) |

Commodities are skip in every one of these cases, except that the years since 2024 are too few to grade.

## Which form to use live

**Last quarter's share revenue x growth in order-book trading, one for one.** It missed by 2.3% over all counted quarters and 1.6% since 2024. **This was found after the score.** It does not change the verdict; against the new rival it would also be held at caution (17 of 23).

## Corrected in results.md

The share verdict and its reason; the fourth quarters; the proven dates; the fee cuts; the new rival; the live form.

## Not confirmed

The fourth quarter of 2025 in print; first prints by line for two quarters of 2024; upload dates for January to September 2017; the fee decisions for 2026 and 2027; trading on other exchanges, price swings and a true average of the index as rivals (no file here); whether anybody already uses this sum.

## My own limits

I had read the tester's code and scores before writing mine, so the rebuild is separate but not blind. I had also seen that the one-for-one form did better.

*Forecasts of a reported figure, not investment advice.*
