# Independent review: Beijing Energy International (0686)

28 December 2026. Reviewer did not make the study. Rebuild: `review.py`, output `out_review.txt`.

## Verdict: I agree, skip. Kong Sun: too few.

**The skip rests entirely on capacity (the size of the plants).** That was the main thing to check, so every forecast was scored against four groups of simple forecasts. The lower of the two measures is shown.

| What the simple forecasts may know | Verdict |
|---|---|
| No capacity at all | worth building (13 of 16; 9.0% against 10.5%), but skip once July to December 2014 is left out |
| Also capacity already printed for the end of the last half-year | **skip** (9 of 16; 9.0% against 5.2%) |
| Also the April or October notice | skip |
| Also the capacity in the notice of the forecast day (the study's rule) | skip (4 of 16; 9.0% against 4.5%) |

The capacity in the notice of the forecast day could fairly be called early data, on our side. It does not matter. Capacity is also printed in the ordinary results papers, months before, and that alone gives skip. The plainest such guess, last half-year's revenue times the growth between the last two closing capacities, needs no output figure and nothing from the newest notice: 9 of 16, 12.5% against 9.7%, and 9.0% against 6.3%. (For ease I took those closing capacities from the notices of the same dates. The papers print them too, but I did not compare every one.) Two earlier studies, Adani Power and Shenhua, also gave capacity to the simple forecasts.

## Rebuilt

- All 24 forecasts, all misses and both grades agree with `out_first.txt` to the last printed digit. Running `score.py` again gives the same file. The fingerprints match.
- Opened: results papers for 2014 (both), 2015 (both), 2016, first half 2018, 2019, 2024, 2025 and first half 2026; notices for the first, second and fourth quarters of 2014 and the fourth of 2024; six alerts. Revenue, output and capacity agree with the inputs. First prints were used. Every notice is older than its results paper.
- Rules were committed before the inputs, and the inputs before the score.

## Mistakes found

1. **The 2014 miss is our own arithmetic, and larger than the study says.** Splitting output by size and days gives 25% too little electricity for the first half of 2014, 11% too little for 2014 and 7% too little for the first half of 2015, measured against the company's own later tables. The first-half 2014 paper already gave a hint: the Qinghai plants had only just finished their trial run.
2. **"For 2014 and 2015 the papers print no split" was wrong.** The 2014 yearly paper gives the owned plants' total, and both 2015 papers give output by province and name the part-owned plants. Corrected in `results.md`.
3. **Neither changes the verdict.** With the printed output, our miss is 8.6% instead of 12.5%, still skip. Even if all four half-years that rest on this split (July 2014 to June 2016) were perfect hits, the lower verdict is skip against every group that knows capacity.
4. **Kong Sun could have 11 counted half-years, not 10.** Its February 2017 notice prints the output of 2016, so January to June 2017 could be forecast. It would have been 17% too low. Eleven is still under 12. July to December 2016 cannot be added, because the output for its first half was not in print.
5. **A harder simple forecast was not named:** half last half-year × capacity growth, half year ago × capacity growth × price change. It misses by 5.6% and 4.5%. It was found after the score and only confirms skip.

## How firm

Leaving out any one half-year never lifts the verdict once capacity is allowed. Total electricity × last half-year's price (6.8%) does better than the study's formula and is also skip.

Kong Sun with capacity growth added, on the eight half-years where it can be worked out: ours 5.5%, capacity 8.7%, last half-year 7.8%. Good, but few and shrinking.

## Permissions and privacy

Only hkexnews.hk was used, at least 10 seconds apart, no refusals (one more request in this review). Committed files hold no personal details, local paths or private-use tables. Plant sizes and purchase dates stand in `score.py` and `frozen_choices.json`; they come from Hong Kong exchange papers.

## Not checked

Kong Sun's 23 alerts; output of the second half of 2015 by the printed table (covered by the perfect-hit test above). No Quartr calls were needed.
