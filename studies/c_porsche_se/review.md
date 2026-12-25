# Independent review: Porsche SE, profit share from Volkswagen (25 December 2026)

**Verdict agreed: skip the formula.** Every number reproduces. The rival that beats it was fixed in time and is fair. The link itself is real: anyone can do a shorter sum that is closer. `results.md` has one wrong number, for the next forecast, and a few loose statements. Code: `review.py`; output: `out_review.txt`.

## What matches

**Rebuild.** All 578 values in `periods.csv` and 39 summary lines of `out_first.txt` match my own code.

| Formula against | All 34 | Counted 15 | Last 8 |
|---|---|---|---|
| **Share x profit, goodwill added back (hardest)** | 23 won, 5.8% v 4.7% | **8 won, 10.5% v 7.0%** | **4 won, 16.8% v 11.7%** |
| Last quarter's ratio, goodwill added back | 20 won, v 5.8% | 8 won, v 9.6% | 4 won, v 15.5% |
| Share x profit | 24 won, v 15.2% | 9 won, v 31.0% | 5 won, v 56.7% |
| Last quarter's ratio | 21 won, v 39.9% | 9 won, v 86.7% | 5 won, v 160.0% |
| Last quarter | 31 won, v 48.5% | 13 won, v 33.3% | 6 won, v 42.6% |
| Porsche SE's own forecast | 25 of 28, 6.9% v 32.2% | 12 won, v 37.5% | 6 won, v 45.6% |
| Year ago x latest growth | 32 won, v 82.4% | 13 won, v 38.4% | 6 won, v 36.1% |
| Year ago | 34 won, v 59.2% | 15 won, v 42.4% | 8 won, v 56.7% |
| Two-year average | 30 of 31, 6.3% v 58.0% | 15 won, v 45.9% | 8 won, v 56.6% |

**Source figures.**

- **Volkswagen's profit:** 17 year-to-date values agree with its reports, for example [Q3 2026 and Q3 2025](https://web.quartr.com/m/sources/s65741416648), [Q2 2026](https://web.quartr.com/m/sources/s57397402547), [Q1 2025](https://web.quartr.com/m/sources/s50001388506), [Q1 2024](https://web.quartr.com/m/sources/s69525030427), [Q3 2019](https://web.quartr.com/m/sources/s74297017507) and [2025](https://web.quartr.com/m/sources/s80583066323). First prints were used: Q1 2024 was later cut from EUR 3,266m to 3,235m.
- **Goodwill:** Porsche SE's own reports print EUR 2.7bn and 6.4bn, or 2.0bn and 4.8bn after minorities. The study has 2,036m and 4,826m.
- **Porsche SE's line:** all 12 values from Q4 2023 on, and the 2019 parts I checked, are in its reports. For January to June 2019 the text says 2,149, the table input 2,150. That changes nothing.
- **Share:** 30.87%, 31.3%, 31.9% and 31.94% are printed as recorded.
- **Dates:** Volkswagen's report dates for Q3 and Q4 2019 and Q1 2024 to Q3 2026 match Quartr's list. Porsche SE's dates that I checked match its calendars. Its Q2 and Q3 2026 files also carry a stamp of the release morning.

## Was the rival fixed in time, and is it fair?

**Fixed in time: yes.** It is in `frozen_choices.json` and `score.py`, committed at 12:38:52 UTC. The figures were committed at 12:51:53, and neither file changed afterwards. The file also says the hardest of all rivals decides.

**What git cannot show:** readable text of 27 reports, including every one from 2024 to 2026, was on the disk between 12:30 and 12:37. That only the masked copies were opened is the tester's word.

**Fair: yes.** The brief asks for every simple forecast to be named, and it has fewer steps than the formula. A side version is our own variant and may not rescue a verdict. This one is a test of whether the charge step earns its place, and it does not.

| Rivals kept | Hardest | Result |
|---|---|---|
| All, as frozen | Shorter sum | 8 of 15, **skip** |
| Without the shorter sum | Last quarter's ratio, goodwill added back | 8 of 15, 10.5% v 9.6%, **skip** |
| Without both goodwill rivals | Share x profit | 9 of 15, 10.5% v 31.0%, **caution** |
| The task's own list | Last quarter | 13 of 15, 10.5% v 33.3%, **worth building** |

So calling the shorter sum a side version does not change the verdict. All three added rivals would have to go to reach "worth building", and even then the formula wins only 9 of 15 against the plain ratio.

## Is the shorter sum worth a forward test? (after the fact)

**Log it, do not build it.**

- **Against the named rivals** the hardest is last quarter's ratio with goodwill added back: 8 of 15, 7.0% v 9.6%, last 8: 5 won. That would be caution.
- **A harder fair rival is the same sum less the middle of all past charges** (about EUR 15m). It misses by 6.5%, and the shorter sum wins only 4 of 15 and 3 of the last 8. That is a skip. I built this rival after seeing the scores.
- **The reason:** the shorter sum was too high in 31 of 34 quarters, usually by about EUR 15m. If anything is logged from Q4 2026, log both.
- **Limits:** the big misses come from Porsche SE's own adjustments, which Volkswagen's profit does not show. Twelve new quarters take until Q3 2029. The first one may contain the Everllence gain, which Porsche SE might book differently.

## The yardstick

Sound: it uses only past figures and is the same for every forecast. It ranges from EUR 531m to 1,212m, so it never gets near zero. I tried six others, including plain euros, eight quarters and the year-ago quarter. Each time the same rival is hardest, the formula wins 8 of 15 with the larger miss, and the answer is skip.

## Exact changes needed in `results.md`

1. **Wrong number.** Replace "and the 31.94% share. The Q3 2026 charge was EUR 10m." with "and the last printed share (31.9%). The Q3 2026 charge was EUR 51m; EUR 10m was the charge of Q2 2026."
2. Replace "Fixed in `frozen_choices.json` and committed before any figure was read." with "Fixed in `frozen_choices.json` and committed before the figures were collected. A few were known already (see the end). Readable copies of 27 reports were on the disk by then; we opened only copies with the digits hidden."
3. Doubt 1: after "It is usually EUR 5m to 30m." add "Since late 2023 it has been outside that range in half of the quarters (minus 72m to 404m)."
4. Doubt 2: replace "**The better sum was found by this test.** Its 7.0% was not a prediction made beforehand." with "**The better sum was named beforehand as a rival, not as our forecast.** It was too high in 31 of 34 quarters, usually by about EUR 15m."
5. After "and the bar would read "worth building"." add "Without the shorter sum alone it is still skip: the plain ratio with goodwill added back misses by 9.6%."
6. Notices table: add "13 August 2025 | 1.6 to 3.6 (half-year report)". Change "Notices with a number" to "Notices and reports with a number".
7. Timing: for Q1 2024 replace "calendar only" with "Quartr's filing date".
8. **Length:** 1,528 words, or 879 outside tables, against a limit of about 800. The timing table could move to a file.

## Notes

- **Not checked:** Porsche SE's figures for 2017, 2018 and 2020 to Q3 2023, apart from the scores built on them; Volkswagen's dates for Q1 and Q2 2019; most of the yearly forecasts.
- **Rules:** the tester reports about four bursts of Quartr calls. I found no other breach. Whether Quartr may be the reading route for Volkswagen's reports is still for the owner to confirm.
- I made no web requests and sent Quartr calls one at a time.
