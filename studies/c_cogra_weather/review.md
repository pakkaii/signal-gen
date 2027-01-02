# Independent review of the Cogra weather test (2 January 2027)

**Agree. The verdict stays skip.** I rebuilt everything from the company notices, the raw weather files and `frozen_choices.json` with my own script (`review.py`, output in `out_review.txt`). I made none of the study. No web request and no Quartr call was used. There is no amendment to the frozen rules.

## The score, rebuilt

Miss as a share of the quarter itself, then as a share of the average quarter.

| | 12 quarters | 20 quarters, wider view |
|---|---|---|
| Our formula | 36.9% / 35.3% | 30.3% / 30.4% |
| Hardest of all 392 simple forecasts | 19.5% / 18.4% | 15.7% / 15.7% |
| Won, last 8 | 4 of 12, 2 | 6 of 20, 2 |
| Word, both measures | skip, skip | skip, skip |

- All numbers match `out_first.txt`; one is 30.3% instead of 30.2%, because the study's degree days are rounded to one decimal.
- Running the study's own scorer again gives `out_first.txt` exactly. The winter, era and 2023 views also match.
- Five of the 392 are doubles: half "a year ago" and half "a year ago x latest growth" is the same sum as "a year ago x half the latest growth". That changes nothing.

## What was checked at the source

- **Notices:** all 12 own notices opened. Each printed figure is the single quarter, not the half-year or the year to date; the parts add up to the company's own totals (within 0.03). Days match, 3 to 11 days after the quarter ends. The count of 12 is right.
- **Two misprints by the company, both harmless:** the notice of January 2019 is dated "8 janvier 2018" in its text (the archive's file name says 2019). The January and April 2024 notices print 24.5 for a half-year whose quarters add to 25.5; the quarters agree with the nine-month total.
- **Weather:** all 67 quarters rebuilt from the raw station files. The same 28 stations come out, and no quarter differs by more than 0.05 degree days. January to March 2017 and 2024, April to June 2019 and January to March 2026 were followed from the readings of one station to the 28-station average. The thinnest station in any counted quarter has 92% of its days.
- **Public on the day:** the file stamps each reading with its entry time only from summer 2025. For the three counted quarters after that, readings went in within minutes, 1.1 hours at the latest. For the other nine the files cannot prove it, though such station messages are normally exchanged at once.

## Is "skip" safe?

**Yes. No error was found that works against the idea and would change the word.** Tried: the import price read in two other ways, no prices at all, only the 13 plain rules, 4.0 instead of 4.1 for April to June 2025, 7.82 instead of 7.88 for October to December 2017, and each quarter left out in turn. Every one says skip. The growth term was left out in the frozen rule itself, so adding it is a new version and not a correction.

**With hindsight, which may not raise the word:**

- 288 versions (six kinds of growth, four sets of stations, six slopes, with and without the floor) were set against the hardest simple forecast. **None reaches caution on any measure.** The best with the latest growth gets to 18.0% against 19.5%.
- The scout's earlier form (a power learned from earlier winters, times growth) misses by 25.5% to 33.2% on the 12: skip.
- Winters only: 7 and 11 quarters, too few for any word. On the 7, no version clears the bar.
- **One version would have said caution:** our formula x half the latest growth (the study's side version S1), moved also by the import price of pellets. It gets 14.9% / 15.1% on the 12 and 14.0% / 14.0% on the 20, and wins 7 of 12 and 12 of 20. It is a sensible form, and the study did not show it. But it was found by putting the weather on 364 forecasts after the score. It falls back to skip when any one of 4 of the 12 quarters (or 8 of the 20) is left out, and also when the import price is read one quarter later or counted from the base quarter.

## Weather on top of the hardest rival: 19.5% to 15.8%

**The direction is probably real; the size is mostly luck.**

- For: when each quarter is given the weather of another year in the same season, only 0.4% of 20,000 draws do as well (4.4% in the wider view). These odds look better than they are, because the pair was picked after the score.
- Against: two spring quarters (April to June 2019 and 2025) give 32 of the 45 points gained, and spring is not when most pellets are burnt. On the 8 extra quarters the same step makes things worse, 12.7% to 14.9%. In the wider view the hardest rival gains 9%, under the 10% needed, and is better in only 10 of 20.

**Worth a fresh test? Not now: no past quarter could count, because every one has been seen, and 12 new ones take three years.** At most, write the rule down and let quarters collect.

## Corrections made in results.md (dated lines)

1. The doubt about the import price said a late price "favours the rival". The opposite holds: with the price one more quarter old the hardest forecast gets harder (16.5% and 14.7%). Skip either way.
2. Slip not mentioned: the first four weather files (2010 to 2013) were downloaded in the 46 seconds before the rules were committed at 14:50:14. They are in the log that was committed with the rules. None holds a counted quarter or its year before.
3. The version that would have said caution is now named, as hindsight.
4. The proof of entry times now covers three counted quarters.

## Doubts left

- 12 quarters is the bare minimum, and the word rests on two very different eras.
- Figures for 2020 to mid-2022 are missing, so the averages for 2024 and 2025 use fewer years than named. What the fuller history would do to the simple forecasts was not measured.
- With nearly 400 simple forecasts on 12 quarters, the hardest one is partly lucky. It does not matter here: the formula also loses to the plain "a year ago x latest growth" (28.6%, 4 of 12).

Privacy: no personal details, account name or local path found in the folder's tracked texts, apart from the public commit name in `commit.sh`, as in every study.

Values: company notices from the French state archive (DILA) and Meteo-France station data, both under the French open licence. Not investment advice.
