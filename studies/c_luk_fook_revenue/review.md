# Independent review: Luk Fook half-year revenue

*27 December 2026. Numbers from `review.py`, printed in `out_review.txt`. Nothing was downloaded.*

## Verdict

**Skip. I agree with the tester.** Luk Fook's revenue can be forecast about as well without its own updates, by applying the growth that the larger jeweller Chow Tai Fook prints in the same weeks. Our forecast was closer in only 9 of 19 half-years, and even "build with caution" needs at least half.

| Grade | Rival | Our miss | Its miss | Won | Last 8 | Word |
|---|---|---|---|---|---|---|
| **A, the verdict** | Chow Tai Fook's growth, or Luk Fook's own number where printed | 5.47% | 6.51% | 9 of 19 | 3 | **skip** |
| A, without the company's own numbers | Chow Tai Fook's growth | 5.47% | 6.81% | 10 of 19 | 4 | caution |
| B, our extra steps | licensed shops grow like own mainland shops | 5.47% | 5.37% | 10 of 19 | 4 | skip |

The frozen file says the worse of the first two is the verdict.

## Is the rival allowed the extra days? Yes

- **The frozen wording is clear, and says it twice.** "5 calendar days before results. Rivals may use everything in print by then, so they may know more than we do." And for this rival: "if out by the cut-off". It was committed before any score.
- **It fits the project.** Toho, Tesla and China Galaxy use the same limit of 5 days.
- **The other side.** An older general rule (`TEST_BRIEF_R4.md`) counts only inputs in print "before the forecast date". The frozen file is later, more precise, and stricter on our own formula. So it stands.
- **What it decides.** Chow Tai Fook was later than our day in four counted halves, by 1, 5, 7 and 1 days. Limited to our day, the tester's check gives 12 of 19. It replaces the missing update by a much weaker forecast. A person would use Chow Tai Fook's first quarter, already out: 10 of 19, caution. With the yuan step as well: 9 of 19, skip. None of these counts.

## Is another company's update a fair simple forecast? Yes, here

- **By the rules:** grade A compares with the hardest forecast that does not use the signal. The frozen file defines the signal as "the company's own quarterly update". Chow Tai Fook's is not that. It was named as a rival before the score, and the idea note had already called it a free rival.
- **Against:** it is the same kind of early data, and the project's protocol lists a rival firm's report among things to test as a signal. If it were left out, we would win 15 of 19 against "half last half, half a year ago", and one flipped win would hold that at caution. So this choice decides between skip and caution. It was made beforehand, so it stands.
- **The Chow Tai Fook study** never mentions Luk Fook's update, neither as rival nor as signal. I ran the mirror test: Luk Fook's growth misses Chow Tai Fook's revenue by 9.2%, against 1.5% for its own form, which is nearer in 16 of 16. That study would not change.

## Rivals that were missing

I committed the list (`review_candidates.md`, c6c8b00) before scoring. A rival added in review may lower or confirm the verdict, never raise it. Company numbers are put in as in the verdict.

| Added rival | Its miss | We win | Word |
|---|---|---|---|
| **Chow Tai Fook's growth, yuan turned into HK$** | 6.43% | **8 of 19** | skip |
| The same with the sales tax step | 6.43% | 8 of 19 | skip |
| Its real revenue growth, where its results were out in time (10 halves) | 5.56% | 8 of 19 | skip |
| Its growth, corrected by the root of last half's error | 6.06% | 9 of 19 | skip |
| Frozen rival, company number only where it is about the half itself | 6.02% | 9 of 19 | skip |
| Its growth, corrected by all of last half's error | 7.29% | 10 of 19 | caution |
| Its latest quarter only | 8.47% | 13 of 19 | caution |
| Half its growth, half "last half and a year ago" | 9.40% | 14 of 19 | caution |
| Year ago with half the latest growth | 16.33% | 15 of 19 | caution |

The first is the real gap. The project gives rivals every free step, and an exchange rate is one. **So "one win short" is too kind: with that step it is two short.** The five hardest all say skip. A mixture on my list, half the yuan version and half the one corrected for last half's error, misses by 6.11% and we win 10 of 19 (caution); it is for information only.

## Robustness

| Half-years | Won | Our miss / rival's | Word |
|---|---|---|---|
| Without September 2019 | 8 of 18 | 5.50% / 5.50% | skip |
| Before 2020 alone | 8 of 13 | 4.51% / 6.57% | caution |
| Since 2024 alone | 1 of 6 | 7.56% / 6.39% | too few to judge |
| Without September 2018 and 2026 (direction in the idea note) | 8 of 17 | 5.75% / 6.86% | skip |
| All 27, with 2020 to 2023 | 13 of 27 | 6.31% / 7.21% | skip |
| One win more | 10 of 19 | | caution |
| One win fewer | 8 of 19 | | skip |

- **Leaving out any one half:** skip if we had won it (9 times), caution if we had lost it (10 times), because 9 of 18 is exactly half. On the frozen rivals the word sits on the edge.
- **September 2019 carries the smaller miss.** The company's sentence of June 2019, "flattish" for the whole year, is off by 24.6%. The same sentence said the first half had the harder comparison. Without it our miss is only 9% smaller, so even a tenth win would not give caution.
- Mean gain: 1.0 point with a standard error of 1.7. Not different from luck.

## What I checked

1. **Score rebuilt with my own code.** All 27 half-years, all 28 rivals and six shorter forms agree to HK$0.1 million. I did not rebuild "group revenue x group growth", the drift form and the other currency reading. Running the tester's scorer again gives the first output exactly.
2. **Revenue.** My own reader confirms all 33 half-year totals, always the year less the first half, as first printed. The parts by market agree in 25 of 29. The other four (September 2012 to March 2014) I checked by hand against the papers, one of them on the upside-down page. All agree.
3. **Updates.** My reader confirms 263 entries of the growth table. For about 25 updates I read the lines used by eye, from April 2013 to October 2026, among them all from January 2024 on. No error. One mismatch of kind: the shop counts of September 2019 cover all brands, those of 2018 only one. Counting alike moves our miss from 5.0% to 4.6% and changes no win.
4. **Chow Tai Fook.** Its table is the same file as in its own reviewed study. Eight updates read again here agree.
5. **Company numbers.** I read all alerts and searched the results papers. Nothing was missed. The profit notices of November 2013, 2015 and 2024 and of June 2016, 2024, 2025 and 2026 give no revenue number.

## Order

Local time, 27 December: rules and scorer 23:46:33 (99ee714), inputs 23:52:09 (1b9d6a7), first score 23:56:13 (646c84a), draft 23:57:03. Rules, scorer, inputs and first output have not changed since.

- **Before the freeze:** the tester lists the misses of three simple forecasts, some directions in words, and a memory of yearly totals. Chow Tai Fook's growth table was copied in 18 seconds before the rules were committed; the draft did not say so. Readable copies of all Luk Fook papers were already on disk.
- **What rests on trust:** that no digit was read. Pictures of the 2013 updates were made two seconds after the commit and the growth table was saved two minutes after it, which fits the story but does not prove it.
- Nothing in the formula is fitted, and the result went against the tester.

## Files in git

No personal details, no papers and no growth table. The draft printed two growth rates and said the table could not be worked out. In fact `out_checks.txt` with `revenue.csv` allows a rough average growth per market since 2024. These are the company's own published facts and the exchange's permission is reported, so I see no rule broken, but the wording was wrong.

## Corrected in results.md

Verdict and reasons; the yuan step; "one half-year short" and what September 2019 does; the later check on our own day, with the fairer versions beside it; the two growth rates taken out; the sentence on what can be worked back; Chow Tai Fook's table seen beforehand; the two halves whose direction was in the idea note; the shop counts of September 2019.

## Not confirmed

That no figure was seen early; the exchange's written permission; Hong Kong's monthly jewellery sales, which might be one more free rival; analysts' forecasts.

## My own limits

I read the tester's code and results before writing mine, so the rebuild is separate but not blind. Section 5 of the output was added after my first run and is for information only.

Forecasts of a reported figure, not investment advice.
