# Review of the Hong Kong bus test (26 December 2026)

**I agree with "skip" for the idea as it was written: keeping KMB and Long Win apart adds nothing. But "skip" should not be read as a verdict on the passenger count.** Against forecasts that do not use the count, both our formula and the plain sum (last half x total passengers x fare change) earn "build with caution".

I rebuilt everything from the saved reports and passenger files with my own code (`review.py`, output in `out_review.txt`). I had read the first part of the test's scorer before writing it. All 271 forecasts I compared are the same.

## The score, four ways

17 halves outside 2020 to 2023. "Won" means closer than the rival.

| Forecast | Rival | Miss | Rival's miss | Won | Last 8 | The bar gives |
|---|---|---|---|---|---|---|
| Ours (two companies apart) | Hardest in the frozen rule: the plain sum | 0.66% | 0.63% | 6 of 17 | 3 | **skip** |
| Ours | Hardest without passengers: last half x fare | 0.66% | 1.55% | 11 of 17 | 5 | **build with caution** |
| Plain sum | Hardest other one in the frozen rule: year ago x total passengers x fare | 0.63% | 0.76% | 13 of 17 | 7 | worth building, but see below |
| Plain sum | Hardest without passengers: last half x fare | 0.63% | 1.55% | 11 of 17 | 5 | **build with caution** |

- The third row flatters the plain sum. Its rival is nearly the same forecast from another starting point. Against our formula the plain sum is only 4% better, which is a skip.
- "Worth building" needs 12 of 17. Both forecasts are one win short against last half x fare.
- One frozen rival uses the passenger count of earlier halves only. It misses by 1.53% on 16 halves. We win 10 of 16, again "caution".

## Is the hardest rival fair?

Yes, for the question the test asked. The brief says rivals may use the obvious part of the public signal, and this one was named before the score. It shows that the split is not needed.

It is not a "simple forecast" in the everyday sense, because it uses the signal being tested. So the honest reading has two parts:

1. **The split: skip.** The two sums differ by 0.24% at most.
2. **The passenger count: useful.** It more than halves the miss.

Would calling the plain sum "caution" be hindsight? Hardly. It was written down before the score. Our own frozen formula gets the same grade against the same rival. But the frozen file made it a rival, not a candidate, so the main session should decide whether to list it separately.

**Missing rivals.** I added three without passengers, after seeing the scores:

| Added rival | Its miss | Ours won | Plain sum won |
|---|---|---|---|
| Last half x fare x average season of up to three normal years | 1.30% | 13 of 17 | 14 of 17 |
| Half last half, half year ago, x fare | 1.42% | 13 of 17 | 12 of 17 |
| Last half x fare x last year's season | 2.01% | 16 of 17 | 17 of 17 |

The first two are harder than last half x fare, yet we beat them more often. Against them the bar would even give "worth building". I would not claim that: these rivals came after the score, and the grade turns on one or two halves.

## The other checks

1. **Revenue: no errors.** All 29 halves match the 30 reports, with second halves as year less first half. All are as first printed. For 2016 the test used the first-printed 6,649.4 and 460.4, not the restated 6,688.3 and 466.7. That is right under the rules.
2. **The 2016 change.** January to June 2017 was reprinted unchanged in August 2018, so it is very probably on the new basis while its starting point is on the old one. This may explain our second-largest miss: 1.29% would become 0.06% if the whole difference sat in July to December 2016. No verdict changes.
3. **Passengers: right.** The government's yearly totals agree with the company's own printed counts within 0.1 million journeys, wherever I found one. Between dated copies one month changed, by 0.04%.
4. **Fares: right.** Dates, sizes and companies match the press releases. The 2021 rate of 5.8% covers only routes KMB runs alone; that year is not counted. Rates before help from the toll fund give 0.61% against 0.59%, still a skip.
5. **Order of work: sound.** Rules and scorer were committed first, then inputs, then the score. The rules, scorer and first output were never changed. All but six results papers were downloaded after the rules. The test says five of those six were opened with numbers hidden and one not at all. I cannot prove that.
6. **Privacy: clean.** No account name, email address or local path in the files or their history, apart from the public commit name.

## Timing

Every fare decision was published before the forecast date that uses it. For passengers, 6 of 17 dates are proven.

The other 11 are likely but not certain. Saved copies since 2020 are 56 to 63 days behind the month they show, and our dates allow 64 to 66. For 11 of the 12 forecast dates from August 2020 to March 2026 a copy shows the month in time. For 5 March 2024 none does; that half is not counted.

| Passenger months | Ours v plain sum | Ours v last half x fare | Plain sum v last half x fare |
|---|---|---|---|
| As frozen | 0.66% v 0.63%, skip | 11 of 17, caution | 11 of 17, caution |
| One less where the date is unproven | 0.68% v 0.66%, skip | 12 of 17, worth building | 11 of 17, caution |
| One less everywhere | 0.67% v 0.65%, skip | 12 of 17, worth building | 12 of 17, worth building |
| Two less everywhere | 0.99% v 0.94%, skip | 11 of 17, caution | 12 of 17, worth building |

Losing a month does not hurt. The extra win is luck.

## One change at a time

- **Against the plain sum, nothing turns the skip.** I changed how the missing month is filled, the fare rates, the January 2019 rise on shared harbour routes, the 2016 basis and the passenger file. I left out 2019, and each half in turn.
- **Other starting points.** Year ago: 0.74%. Average of both: 0.56%, which is 12% better than the plain sum but wins only 8 of 17, so still a skip. The average on total passengers gives 0.55%.
- **Against last half x fare the grade is never below caution.** It is caution with any one half left out. A few changes add the twelfth win and lift it to "worth building".
- **The gain is mostly in July to December:** 0.63% against 2.11%. In January to June it is 0.68% against 1.05%, with 5 of 9 won.

## Access and terms

- **Passenger table: may be committed.** Both tables are listed on DATA.GOV.HK, whose terms allow copying and sharing with credit. The credit is in `results.md`. The Transport Department's notice bans republishing its own site's contents. Its files sit on that site, so the permission rests on the DATA.GOV.HK listing. The user guide it also downloaded stays local.
- **Revenue tables come from HKEXnews.** `revenue.csv` and `printed.csv` are committed, as in the MTR and Cross-Harbour tests. Other Hong Kong tests kept such tables local. The permission is owner-reported and was not seen, so I cannot say it covers publishing. **Settle this before a push.**
- **Fares:** only dates, rates and links are committed. That is fine.
- **Slips.** One GovHK page was opened 17 seconds before its robots file. The Legislative Council's robots file and terms were not read in this test, though they had been the day before for MTR. The archive's robots file was never asked for. It answers 403 with "Missing Authentication Token", which looks like an address that does not exist rather than a refusal. Read strictly, the project's 403 rule needs a ruling here. Two sites were read at the same time for about two minutes.

## Corrected in results.md

The basis of early 2017; the grade against forecasts without passengers, and a missing rival; how thin the timing margin is; and the slips. The verdict line is untouched.

## Strongest objection

The rival that sinks the idea is the idea itself, minus a detail. A reader who sees only "skip" would wrongly think the free passenger count is worthless. The other side: without the count, last half x fare is already within 1.55%, and in January to June the gain is small.

This review made two web requests, both for robots files, and no Quartr calls.
