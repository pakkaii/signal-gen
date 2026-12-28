# Review: China Gas from its arm's accounts

28 December 2026, by someone who did not make the test. **Agreed: skip**, under both readings and in grade B.

## Checked

- **Score.** Rebuilt from the notices with my own code. 15 halves, ours 28.2% / 29.4%, hardest rival 19.1% / 20.4%, 5 won, 3 of the last 8. All matches.
- **The arm.** All 52 profit figures read again: right line, period and unit. The revenue is far too large for the parent alone, so the accounts cover its subsidiaries.
- **The group.** Five figures agree with the company's reports: Septembers 2016 to 2019, year to March 2016.
- **Hardest rival.** Named in the scorer before targets and arm profits were collected; uses only what was in print. I did not check the targets again. The average of the last two halves needs none and also beats us (21.3%).
- **March 2016.** Added in a commit ten minutes before the score. It made us look worse; still skip without it.

## Is the missing link real?

Partly. The -0.07 is fragile:

| Halves | Correlation |
|---|---|
| All 15 | -0.07 |
| Without two with a changed profit label | +0.36 |
| April to September (8) | +0.67 |
| October to March (7) | -0.46 |

The label "attributable to owners" (spring notices 2019 to 2021) probably marks a real difference: a flaw in the input, not a misreading. It hides a weak link, not a good signal. Had we hit both touched halves exactly, we would still miss by 20% against 19%.

The plain reason for the rest: exchange losses, legal claims, joint ventures and associates move the group. They explain its fall in the year to March 2016.

## Corrected in results.md

"Hardly moves with the group's" was too strong. "Only fingerprints are published" was wrong. One forecast removed, two views rounded.

## Remove before publishing

*Done on 28 December 2026: these lines were taken out of every version before publishing. Full copies are kept locally.*

| File, lines | Commits | Why |
|---|---|---|
| `out_first.txt` 2 to 24 | 805cd6c on | forecasts by half: give the arm's yearly change to within HK$11 million |
| `out_first.txt` 207, 208 | 805cd6c on | view without one half: gives that half roughly |
| `out_checks.txt` 4, 5, 9, 10, 14, 15, 40, 41, 45, 46 | 0645064 on | same |
| `results.md` 29, 56, 57 | 0645064, 09134aa | same (fixed now) |

`score.py` prints the first block again when run. No printed figure of the arm, personal detail or headline found.
