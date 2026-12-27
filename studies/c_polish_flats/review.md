# Review of the three Polish flat builders (27 December 2026)

## Verdict

| | Tester | Reviewer | Why |
|---|---|---|---|
| Lokum | worth building | **worth building, agree** | 22 of 24 against the hardest named forecast. At worst 20 of 23 against any of 37 |
| Atal | worth building | **worth building, agree** | 16 of 19. At worst 15 of 19 (79%) |
| Develia | worth building, fragile | **caution, disagree** | 14 of 19 and 5 of the last 8 sit exactly on the bar. At worst 13 of 19 (68%) |
| All three | worth building | **worth building, agree** | 55 of 62, and 22 of 24 calendar quarters. At worst 51 of 62 and 22 of 24 |

The arithmetic is right. The wide pass is real, but it is mostly bookkeeping: the companies print the flats they will count as revenue, weeks before the revenue.

## Why Develia drops

Either reason is enough.

1. **One flipped quarter undoes it.** With 13 of 19 and 4 of the last 8 it fails both bars. The project's written rule (`DEEP_TEST_PROTOCOL.md` and `TRIO7_BRIEF.md`) holds such a pass at caution. The study saw the fragility and kept the higher word.
2. **A required rival was missing.** `ROUND8_TEST_BRIEF.md`, point 12, asks for the averages of three, four and six quarters as stand-ins where there is no company target. Only four was named. With three, the rival's miss is the smallest of all (24.4%, against 25.2%), and Develia wins 13 of 19.

Also: since 2024, the only years with a company target, Develia won 7 of 11 (64%). It lost three quarters in a row in 2025.

**The version without joint-venture flats** wins 15 of 19 and survives a flipped quarter. It was fixed beforehand as a side view, so it cannot raise the verdict. It is still the better one to run.

## What was rebuilt

`review.py` is separate code written from the frozen rules. All 104 forecasts and all 18 named rivals came out the same.

- **Dates:** for all 62 counted quarters, the saved page carries the date used, and the count (or the running total it comes from) stands on that page. None comes from a results page. Leads are right, including Atal's 11 days.
- **Leakage:** none. In all 62, the four quarters behind the revenue per flat had been reported before the notice day. For Develia's first quarter of 2019 the newest results were one quarter older, and the formula respected that.
- **Revenue:** 44 sums in saved press articles, 32 of Lokum's own group report pages and 8 group totals for Atal and Develia on Quartr. None differs. Two of the 8 I read in Develia's own report for the third quarter of 2025; the other six come from Quartr's table of reported figures. The 2024 comparison figure in that report was not restated.
- **Fourth quarters** are the full year less nine months. Both are in print on results day, so that is fair.

## The rivals

- **How the hardest was chosen:** by smallest average miss, per company, after scoring. That is what the frozen file says.
- **Win counts are the same by both measures of miss,** because the same quarter is divided by the same number.
- **Nineteen forecasts nobody named** were added: other averages, target mixes, seasonal shares, last year's total less what is done, and the average of all named ones. For Atal, half target and half four-quarter average is harder than the named rival (24.4% miss, not 33.6%). Atal still wins 15 of 19. This mix should also have been named, under point 4 of the same brief.
- One added rival (last year's revenue less what is done) holds Atal to 4 of the last 8. Its miss is 50%, so it is not the hardest.
- **A 72% miss for Lokum is really the best of them.** Its revenue moves from almost nothing to over 200 million zloty. The best forecast I added missed by 67%.
- **Not scored:** flats due to be finished, from the previous report. I had no table of them.

## Same problem as Dom Development?

**No.** Dom Development's formula carried a flat-price step that its rival lacked. This formula has no such step, and "year ago x flat prices" was named. With every price lag from two to ten quarters, all three companies beat it well: Lokum 22 of 24, Atal 18 of 19, Develia at least 16 of 19.

## Slips: could a choice have been made after seeing figures?

- **The scorer and the rules did not change** after commit 72f95ba.
- **The 29 seconds prove nothing either way.** The scorer was public to the tester for 13 minutes while the inputs were being made, so a trial run cannot be ruled out. What protects the result is that I found the dates and counts in the saved pages again.
- **Some inputs were chosen after revenue pages were open:** the wording of targets, Atal's 2016 split, joint ventures and land. Leaving out the two targets worded "as good as last year" changes no grade. Develia's targets since 2024 are plain printed ranges, so there was nothing to choose.
- 80 pages of results were downloaded before the freeze. The study says they were not opened. That cannot be checked.
- **A missed target:** Develia raised its 2023 target on 2 October 2023. It touches only 2023, which is not counted.

## Wording

- "Most of this is bookkeeping" is said plainly. It should have been the first paragraph, not the one after the table.
- "The number is public the moment it is printed" and "this test says nothing about share prices" are fair.
- Our own averaging adds little: simply using last quarter's revenue per flat is closer in 33 of 62 quarters. The study says so.

## Privacy: fix before any push

Nothing from this study is on the remote yet. No email address of a person, private path or Windows account name is in the tracked files. But:

1. **`requests_log.csv` gives away press-copy counts.** About 30 link names contain flats handed over in a period, and 10 contain the names of company managers.
2. **`input_notes.json` and `results.md` state some counts** (the 2016 and 2018 splits, Develia's joint-venture flats, Atal's corrected quarter).
3. **`make_revenue.py` lists 83 revenue totals** typed from press articles.

I was not allowed to edit these files. The old versions are also in four local commits, so masking the files alone does not remove them.

## Remaining doubts

- **Company targets may be missing:** none was found for Lokum in 2024 to 2026 or for Develia in 2017 to 2019. With the true yearly number given to the rival wherever a target is missing, Lokum still passes (21 of 24) and Develia falls to 11 of 19.
- **A perfectly accurate target would nearly match the count.** Given the true yearly number in every quarter, Atal wins only 11 of 19 and Lokum 17 of 24. No company's target is that good, but the count is worth less in years when one is.
- **The pool is not 62 separate tests.** The three share the same calendar quarters. Without Lokum it still passes: 32 of 38, and at worst 18 of 23 calendar quarters.
- **Averages longer than four quarters** weaken Develia (10 of 15 with eight).
- **Atal bought Budner in 2026.** How its flats enter the count is unknown.

## My own slips

- I made two Quartr calls in one message, once. Both were answered. Five calls in all, no web fetches.
- I ran the study's `score.py` once to compare its output. It rewrote `data/forecasts.csv` with the same scorer and inputs; its printout matched `out_first.txt`.
- The nineteen extra rivals were chosen after the scores were known. They can only lower a verdict.

## Added after the review, 27 December 2026

The three points under "Privacy" were dealt with before anything was published, in the files and in the unpublished commits: article titles left the request log, the press totals moved to the local `data/` folder, and the counts were put into words. Commit names above are the new ones; times and scores did not change.
