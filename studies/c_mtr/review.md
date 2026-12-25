# Independent review: MTR, Hong Kong rail revenue (26 December 2026)

**Verdict not agreed: the project's rules give "build with caution", only just.** "Skip" is more cautious and defensible, but not for the reason `results.md` gives. Every number reproduces. Code: `review.py`; output: `out_review.txt`.

## What matches

| Check | Result |
|---|---|
| Forecasts and rivals, own code | 396 of 396, largest gap HK$0.05m (rounding) |
| Score lines in both output files | 306 of 306 |
| Revenue figures printed in the paper credited | 216 of 231; the other 15 are worked out or combined, as stated |
| July to December = full year less January to June | all halves |
| First-printed totals repeated a year later | 29 of 29 |
| Dates and links against the exchange's list | 33 of 33 |
| Passengers, four services, against the results papers | 108 of 111; three differ by 0.1m |
| Light Rail and Bus passengers | fits in 33 of 33, a weak check (Intercity is mixed in) |

No forecast used later information.

## Which verdict?

**The rule on new lines** (`DEEP_TEST_PROTOCOL.md`): "Where growth comes from known capacity changes (new plants, new units, acquisitions), add a simple forecast that knows them: last year's figure plus the known addition."

So a rival is required, but not the tester's. The rule's own form misses by 5.66%, and we win 19 of 20. The tester instead repaired the hardest rival, after seeing the score. It uses only public facts, but other forms are as fair:

| Rival that knows the new line | Our miss is smaller by | Reads |
|---|---|---|
| Rule's form: year ago + addition | 73.5% | caution |
| Tester's | 9.96% | skip |
| Tester's, x fare | 10.5% | caution |
| Line counted by months / doubled / by its own passengers | 9.6% / 7.0% / 8.4% | skip |
| Frozen forecast + addition | 9.1% | skip |
| Last half made full, then x passengers | 10.1% | caution |
| (Last half + addition) x other passengers | 10.7% | caution |

The tester's "skip" rests on 0.0006 points of average miss. Moving the unverified 2013 and 2014 fare days by a week reverses it.

**The deciding sentence:** a form is caution "only if, outside 2020 to 2023, its average miss is at least 10% smaller than the hardest simple forecast's and it wins at least half the periods." Against the frozen hardest rival it is 20% smaller, with 12 of 20 won.

**How firm is each?**

| Test | Frozen rival | Tester's rival |
|---|---|---|
| Without January to June 2019 | 8.7%, 11 of 19: skip | same |
| Last 8 | 35%, 6 won | 19%, 6 won |
| Last month always missing | 17%, 11 won: caution | 6.8%: skip |
| Last two months missing | 7.5%, 10 won: skip | worse than the rival |
| Halves that can flip before under half are won | 2 | 2 |
| Single halves whose removal gives under 10% | 1 | 11 |

**I would sign "build with caution", and not build it as it stands.** The frozen rule decides, not a rival shaped after the score. The best case for "skip" is the 8.7%. The rules want that reported, not used as the verdict.

## Hardest rival by period

| Period | Hardest | Its miss | Ours | Won |
|---|---|---|---|---|
| 2012 to 2019 | last half x passengers | 1.84% | 1.46% | 9 of 15 |
| 2024 on | the same x fare | **1.45%** | 1.60% | 2 of 5 |
| Without 2019 | the same x fare | **1.50%** | 1.51% | 8 of 18 |
| January to June | the same x fare | 2.00% | 1.51% | 6 of 11 |
| July to December | last half x passengers | 1.64% | 1.48% | 5 of 9 |
| 2020 to 2023 | the same x fare | **7.19%** | 13.26% | 2 of 8 |

## Problems, by importance

1. **The verdict's reason** (above).
2. **The live forecast gives away a passenger figure.** From `results.md` or `out_extra.txt`, growth in total passengers after June 2026 follows within 0.02%. No results paper has it.
3. **Past half-year growth in total passengers** follows from `out_first_public.txt` with `out_checks.txt`, usually within 0.1 point. MTR's results papers print the counts, so the harm is small. Monthly or single-service counts do not follow, and the table was never committed. Clean the unpushed history before any push.
4. **MTR's terms are stricter than quoted.** Users may not "create derivative works of, or in any way exploit, any of the Content". The owner should rule on that.
5. **"No revisions seen" is wrong.** High Speed Rail for January 2020 was later cut by about 2%; the check skipped that column.
6. **Timing proof is 12 of 20, not 13.** The copy for January to June 2016 shows only January.
7. **Internet Archive:** 76 requests without reading its robots file or terms. That breaks a rule. HKEXnews: no robots check logged.

No personal details found beyond the public commit identity.

## Exact changes needed in `results.md`

1. Verdict: "**Verdict: build with caution, only just, and we would not build it as it stands.** The miss was 1.50% against 1.88%, 12 of 20 won. Without January to June 2019 the lead is 8.7%, under the 10% bar. Independently reviewed: see `review.md`."
2. Second paragraph: "The protocol asks for a rival that knows a new line has opened: last year's figure plus the addition. It misses by 5.66%. Harder ones, built after the score, cut our lead to between 7.0% and 10.7%, so a cautious reader could say skip."
3. Below the first table: "With the last month always missing the lead is 17%; with the last two, 7.5%."
4. After "We beat it in only 10 of 20." add: "Year ago x total passengers x fare was closer than ours in 11 of 20."
5. Proof: "12 of 20"; "The other 8 (all of 2012 to 2014, January to June 2016 and 2026)"; "On the 12 alone: 1.61% against 2.36%, won 8."
6. Replace "No revisions seen" with: "One revision seen: High Speed Rail, January 2020, about 2%, not in a counted half."
7. Next: replace the four forecasts with "The live forecast stays local."
8. Sources: quote the clause in problem 4.
9. Figure: add "Fare rebates are not modelled. The 2018 fare date was corrected from 3 to 30 June before the first score; with 3 June the miss is 1.48%."
10. Slips: add problem 7.

## Not checked

The fare days of 2011, 2013 and 2014. No web or Quartr calls.
