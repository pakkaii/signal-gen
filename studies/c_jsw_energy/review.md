# Review of the JSW Energy test (26 December 2026)

**I agree: skip.** My own code gives the same score: 8 of 17 quarters won, 4.33% average miss against 4.10%, and 3 of the last 8. The main rule wins less than half and misses by more than the best simple forecast, so no other word fits.

## What I rebuilt

- **Plant files:** I read all 34 quarter-end files and both single-day files again. They match the committed table exactly.
- **Scores:** every miss matches `misses.csv` to rounding, for the main rule and for the better side version. `score.py` still prints `out_first.txt` unchanged. The rules and the scorer have not changed since the first commit.
- **Slides:** 17 sets on disk show the date and the figures used. They cover 15 of the 17 counted quarters. I read July to September 2026 on Quartr. Its half-year columns also confirm April to June 2026, to within 1 million units.
- **Share of the business:** the 72% and 75% of revenue and the 70% of power are right.

## The questions asked

1. **Main rule.** It is the one in the idea note and in the frozen file, and it was chosen before the figures. Point 19 compares it with the best forecast that does not use the plant report. That comparison gives skip, and it stays skip whichever quarter is removed.
2. **The better side version** (11 of 17, 1.62%, last 8: 7 of 8). The numbers are right. It cannot rescue the verdict: it was a side version, and it falls short of 70% anyway. Its weak years were not shown. In 2022 and 2023 it missed by 4.5%, against 1.9% for the simpler split. Over all 28 quarters the two are level (3.3% and 3.2%). It also does not measure Ratnagiri at all, about 29% of the coal output in 2024 to 2026. `results.md` now calls it a candidate to fix for new quarters.
3. **Best simple forecast.** No figure from the future leaks in. Purchases and start dates were public by the forecast date, and the averages use only printed quarters. One date is early: Utkal's second unit is counted from 15 January 2025, when it joined the grid. Later slides say it was commissioned in March. With only that date changed in `score.py`, the main rule wins 9 or 10 of 17 at 4.33%, against 4.32% to 4.35%. Still skip.
4. **A harder simple forecast.** Using three past years for hydro beats the study's best one on the 14 quarters where it exists (3.6% against 4.0%). It makes the skip firmer.
5. **Ratnagiri.** Confirmed. The files show 1,200 megawatts up to September 2021 and 300 from December 2021. Before the change JSW's figure was 0.91 to 0.92 of the plant count. In the next quarter it was 11 times the count. Without Ratnagiri the coal ratio stays between 0.90 and 0.98.
6. **Timing.** The file dates match the server dates in the download log: 1 to 9 days after the quarter, 16 to 45 days before the results. The files may have been changed before their last change date, which would only make them earlier.
7. **Terms and files.** JSW's documents and the table of reported figures are not in git and never were. The file store refused its robots address at 14:45:01 UTC. That is the only request to it in the logs, before or after. The scripts skip its links.
8. **Downloads.** The two single-day files were disclosed. The 34 press releases, 36 results pages and 7 notices were not. Now added.

## Slips

- Three early figures, not two, came from later slides. None touches a counted quarter's score for the main rule.
- The log gives one time range for all six Quartr calls (14:47 to 15:06), and it starts before the rules were saved at 15:02. So the log does not prove that the last two quarters were read after that, as the frozen file promises.
- Rules, inputs and score came within seven minutes. The order is right but the gap is short.
- `misses.csv` and the public plant table together let a reader work out quarter-to-quarter growth in the reported figure, though not its level. The owner may want to know this, given the site's terms. Settled on 27 December 2026: they were taken out of this folder and of its earlier commits before publishing. The full files stay on our computer.

## Remaining doubts

- The start date of the Tidong plant was not checked. It is a small plant.
- I did not check the exchanges' sites for early output notices.
- The main rule and the best simple forecast are close. The skip rests on the 70% and 10% bars, not on a wide gap.
