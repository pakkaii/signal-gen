# Independent review: Evergreen Marine, gross margin from known revenue (26 December 2026)

**Verdict agreed: skip.** Everything reproduces, and no change I tried gives another word.

**What the test really found:** known revenue helps, but a cost line that moves partly with revenue uses it better than our formula does. The rival that beat us also needs the early revenue.

Code: `review.py`; output: `out_review.txt`.

## What matches

| Check | Result |
|---|---|
| Forecasts, rivals, actual margins and leads, own code | 752 of 752 |
| Reported figures against 9 company reports | all match |
| Evergreen's fuel shares against its slides | 13 of 13 |
| Orient Overseas fuel shares against its reports | 6 of 6 |
| Rules after the first commit | unchanged; one printing fix in the scorer |

The reports opened were Evergreen's for 2014, April to June 2017, 2018, January to March 2019, January to March 2024, July to September 2024, 2025 and July to September 2026, and Wan Hai's for January to March 2024.

## The rival that beat us

**It is fair.** Its costs come from last quarter's report. Its slope uses only pairs of quarters that ended before the forecast quarter. Its only fresh input is this quarter's revenue, the same one we use.

For information only, the rival against forecasts that do not use early revenue:

| Evergreen quarters | Rival's miss | Last quarter's margin | Rival won | Year ago | Rival won |
|---|---|---|---|---|---|
| **Counted (33)** | **3.26 points** | **5.76** | **22** | 9.83 | 25 |
| 2014 to 2019 (22) | 3.14 | 3.69 | 12 | 7.23 | 16 |
| 2024 on (11) | 3.50 | 9.91 | 10 | 15.03 | 9 |
| Last 8 | 3.40 | 8.65 | 7 | 14.47 | 7 |

- **This is not a pass.** The rival was picked because it scored best on these same quarters. 22 of 33 is 67%, under the 70% bar. At most it would read "caution", and only a new test on future quarters could earn that.
- **Most of the gain is since 2024**, when revenue swung hard. Before 2020 it won 12 of 22.
- **The exact slope matters little.** Costs moving half as much as revenue, with nothing fitted, miss by 3.16. Our own volume version misses by 3.20.
- Wan Hai (9 of 11) and Yang Ming (8 of 10) agree against last quarter's margin, but they share the same freight cycle.

## January to March 2019 (lease change)

**Leaving it out was right.** The report confirms the new rules from 1 January 2019, with 2018 not restated. The quarter was named before scoring.

- Finance costs rose by 2.1 points of revenue on a year earlier. That explains only part of our 5.8-point miss.
- Later 2019 forecasts start from costs already on the new basis.
- The rival's slope still includes the old-to-new pair. Without it: 3.27 instead of 3.26.
- With the quarter counted: 3.91 against 3.29, 17 of 34.
- **Not mentioned by the tester:** Evergreen bought Hatsu Marine (Hong Kong) in December 2018. The rules said purchases would be noted.

## The monthly revenue check

**"One quarter matched" is not quite right.** The file gives one nine-month total, January to September 2026, for each firm. All three match to within NT$1 thousand. No single quarter was checked, and nothing before 2026. `results.md` words this correctly.

So the revenue behind 30 of the 33 counted quarters is an unchecked stand-in for the monthly notices.

## Timing

**Two fuel shares were used too early.** The slides filed under 15 March 2024 quote the IMF's April 2024 forecasts and first-quarter revenue. Those filed under 15 March 2026 show oil prices to 16 April. Both were used on 11 April.

| With the older shares | Our miss | Rival | Won |
|---|---|---|---|
| Evergreen | 3.85 | 3.26 | 17 of 33 |
| Wan Hai, against the obvious version | 2.18 | 3.48 | 10 of 13 |

Other slide dates may also be early, but the shares they carry equal the one before or were used months later.

## How firm

| Change | Our miss | Rival | Won |
|---|---|---|---|
| Any one quarter out | at least 0.43 behind | | skip, 33 of 33 |
| Any two quarters out | | | skip, 528 of 528 |
| Oil price lag 0 to 3 months | 3.82 to 4.08 | 3.26 | 16 to 18 |
| Fuel share halved to half as much again | 3.86 to 4.01 | 3.26 | 15 to 19 |

## Fixed in results.md

1. Four dates were read in the reports, not five.
2. The two early fuel shares.
3. "Knowing revenue helps a lot" rests on 2024 to 2026. In 2014 to 2019 our formula did worse than last quarter's margin (3.90 against 3.69).
4. The rival also uses early revenue.
5. The 2018 purchase.
6. The 2025 report is dated 13 March 2026, not 15 March.

## Doubts left

- **Order of work.** Rules were committed at 02:42, figures at 02:52, the score at 02:53. The commits show the right order. They cannot show that nobody looked early.
- **One-month profit notices** from 2024 on remain unverified. I did not look again. A notice could only add a harder rival, so it cannot rescue the verdict.
- **Permissions** for the Orient Overseas reports are as reported by the owner; I have not seen them.

No personal details, private paths or raw publisher tables are in git. I used 13 Quartr calls and made no web requests.
