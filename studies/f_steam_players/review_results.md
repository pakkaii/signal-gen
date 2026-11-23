# Steam review counts: extension of the Steam test (22 to 23 November 2026)

## Verdict for the review signal

**build with caution**, for 11 bit studios and CD Projekt only. **skip** for Paradox, Pearl Abyss and Ubisoft. Krafton: **promising but too few quarters to trust** (weakly). Nothing is recorded as "worth building".

Review counts do follow revenue for the paid-game companies about as closely as player counts do, but they forecast it no better than players for Paradox and CD Projekt. The one place they are clearly ahead is 11 bit since 2024.

**The last eight quarters are not a clean holdout here.** They were scored once for the player-count forecasters, and those results were read before this work began. The review choices were still frozen with those quarters blanked, and scored once, but any result below that looks like a pass needs fresh quarters before it can be trusted.

## What was tested

- **Signal.** A review is a thumbs-up or thumbs-down a Steam user leaves on a game's store page. Only accounts that own the game can leave one, so the monthly count is a rough stand-in for copies sold. Player counts, tested earlier, measure activity instead. Source: Valve's public review histogram, one file per app, giving positive and negative reviews for every month of the app's life.
- **Apps.** All 95 games in `apps.csv`, plus all 449 add-ons (downloadable content sold separately, each with its own reviews) of Paradox (394), 11 bit (43) and CD Projekt (12). The request cap did not bind; nothing was dropped. 30 add-ons have no reviews.
- **Handling.** November 2026 (part-month) is dropped. 172 young or small apps come as weekly counts; each week is split between months by days. Positive and negative are kept apart, because a "review bomb" (a burst of protest reviews) is not sales. Games bought by a company later count from the purchase month.
- **Forecasters written down before any scoring.** Reviews in the quarter, in four kinds (total or positive only; games only or games plus add-ons), times revenue per review taken (a) as the average of the last four quarters or (b) from the same quarter a year earlier: eight candidates. Last quarter's ratio alone was scored for the record. One blend named in advance: the average of the named review forecaster and the player forecaster named in the earlier test.
- **Naming rule (run by script with the last eight quarters blanked).** The candidate with the lowest average miss before the holdout and outside 2020 to 2023, if at least 12 such quarters exist; otherwise total reviews with add-ons times the four-quarter ratio. Choices are in `reviews_frozen_choices.json`.
- **Simple forecasts, all five on the same quarters:** same as last quarter, same growth as last quarter, same quarter a year ago, four-quarter average, average of the same quarter in the last two years. The hardest on each view decides.
- **Public inputs only.** An earlier reported figure is used only if it was published before the quarter being forecast; the lead is measured from the later of the signal date and that figure's release.
- **Timing.** Full quarter; first two months; and "quarter plus" (one extra month where it ended at least 14 days before results). Whole months only: the histogram gives daily counts only for the last 30 days, so "days up to 14 days before results" could not be rebuilt for the past.

## Does the review count see the company?

Correlation of quarterly changes in the figure with changes in each signal, quarters before the holdout (1 = move together, 0 = unrelated):

| Company | Reviews, total | Reviews, positive | Players, average | Players, peak | Reviews moved one month later |
|---|---|---|---|---|---|
| Paradox | 0.80 | 0.74 | 0.78 | 0.79 | 0.68 |
| 11 bit | 0.84 | 0.84 | 0.86 | 0.88 | 0.50 |
| CD Projekt | 0.81 | 0.80 | 0.71 | 0.80 | 0.84 |
| Pearl Abyss (Black Desert) | -0.16 | -0.27 | 0.52 | 0.48 | -0.21 |
| Krafton | 0.33 | 0.33 | 0.20 | 0.19 | 0.07 |
| Ubisoft PC | 0.60 | 0.59 | 0.41 | 0.42 | 0.56 |

- **Delay.** Moving the review window a month later lowers the fit everywhere except CD Projekt, and two months later breaks it. So reviews trail purchases by less than a month for most of these companies.
- **Paradox's own Steam revenue:** 0.90 for reviews and 0.96 to 0.98 for players, on six quarters. Too few to judge; information only.
- Revenue per review still moves 19% to 35% a quarter (Paradox 21%, 11 bit 19%, CD Projekt 35%), so the ratio is not steady.
- Reviews do not see Black Desert at all (a free-to-start service game whose money is in-game spending).

## Results by company

Each cell: quarters won / quarters scored, average miss % against the hardest simple forecast's miss % on the same quarters. "Players" is the forecaster named in the earlier test. Fewer quarters than in the earlier write-up, because the two-year simple forecast needs eight earlier quarters.

### 11 bit studios (named: total reviews, games only, x four-quarter ratio)

| View | Reviews | Players | Blend | Hardest simple |
|---|---|---|---|---|
| All | 27/38, 27.8 v 39.5 | 24/38, 28.1 | 28/38, 27.4 | four-quarter average |
| Outside 2020-23 | 16/22, 28.5 v 45.2 | 14/22, 29.6 | 16/22, 28.1 | four-quarter average |
| Before holdout, outside 2020-23 | 10/14, 32.4 v 46.7 | 10/14, 23.8 | 10/14, 26.7 | four-quarter average |
| 2024 on | 6/10, 19.5 v 31.2 | 5/10, 33.7 | 5/10, 26.6 | two-year average |
| Last eight | 5/8, 21.5 v 35.3 | 4/8, 39.7 | 4/8, 30.6 | two-year average |

Wins against each simple forecast over all 38 quarters: last quarter 28, same growth 31, year ago 27, four-quarter average 27, two-year average 23. Last eleven misses: 4 too high, 6 too low, 1 exact (no one-sided drift). All four four-quarter-ratio versions give the same record; the four year-ago versions lost before the holdout (6 or 7 of 14) and won 7 of 8 on it.

This clears every numeric bar (71% and 73% wins, 5 of 8) but by the smallest possible margin, on a holdout that was not clean, and the typical miss is still 20 to 30%. Before the holdout the player forecaster was the better of the two (23.8% against 32.4%).

### CD Projekt (named by default, 10 quarters before the holdout: total reviews with add-ons x four-quarter ratio)

| View | Reviews | Players | Blend | Hardest simple |
|---|---|---|---|---|
| All | 22/34, 28.9 v 53.2 | 21/34, 27.8 | 23/34, 25.4 | year ago |
| Outside 2020-23 | 11/18, 23.7 v 31.0 | 11/18, 24.5 | 13/18, 20.0 | four-quarter average |
| Before holdout, outside 2020-23 | 3/10, 28.5 v 15.4 | 3/10, 30.2 | 5/10, 22.0 | same growth |
| 2024 on | 7/10, 17.2 v 27.1 | 6/10, 15.8 | 7/10, 16.3 | two-year average |
| Last eight | 5/8, 17.7 v 21.7 | 6/8, 17.5 | 5/8, 17.4 | four-quarter average |

Same picture as players: it lost before the holdout and the advantage is the last eight quarters themselves. Reviews and players are near-identical here. The "quarter plus one month" version did better recently (14/18 outside 2020-23; 7/8 on the last eight, 14.6% v 21.7%) but lost before the holdout like the rest and was not named; information only.

### Paradox (named: total reviews with add-ons x year-ago ratio)

| View | Reviews | Players | Blend | Hardest simple |
|---|---|---|---|---|
| All | 19/39, 29.4 v 21.1 | 22/39, 16.4 | 22/39, 19.1 | two-year average |
| Outside 2020-23 | 13/23, 31.3 v 18.4 | 11/23, 16.8 | 14/23, 18.8 | year ago |
| Before holdout, outside 2020-23 | 9/15, 23.6 v 19.4 | 7/15, 19.3 | 9/15, 16.6 | year ago |
| 2024 on | 3/11, 37.8 v 8.7 | 3/11, 15.1 | 5/11, 21.8 | two-year average |
| Last eight | 2/8, 45.7 v 11.2 | 3/8, 12.2 | 5/8, 22.8 | two-year average |

The named forecaster was 250% too high for Q3 2026: in September 2026 fourteen Paradox games received a wave of negative reviews (Hearts of Iron IV 40,373 against a usual 370; Europa Universalis IV 10,284 against 32). The cause was not looked up and is unverified. Without that quarter the named forecaster still loses (last seven: 2/7, 16.5% v 11.5%). Positive-only versions were not hurt (last eight 8.4 to 9.7% v 11.2%) but won only 3 or 4 of 8 and lost before the holdout (26.7 to 35.8% v 19.4%). Against Paradox's own Steam revenue (7 quarters, information only): 49.9% v 10.6%.

### Krafton, Pearl Abyss, Ubisoft

| Company (named) | All | Outside 2020-23 | Before holdout, outside | 2024 on | Last eight |
|---|---|---|---|---|---|
| Krafton reviews | 8/15, 23.1 v 25.1 | 6/11, 25.1 v 26.7 | 1/3 | 6/11 | 3/8, 27.3 v 25.6 |
| Krafton players | 8/15, 28.7 | 5/11, 32.9 | 1/3 | 5/11 | 3/8, 35.3 |
| Pearl Abyss reviews | 6/25, 28.5 v 10.5 | 3/11, 17.1 v 10.0 | 2/3 | 3/11 | 2/8, 19.6 v 7.8 |
| Pearl Abyss players | 11/25, 13.9 | 6/11, 14.1 | 2/3 | 6/11 | 4/8, 17.1 |
| Ubisoft PC reviews | 16/37, 62.4 v 36.1 | 11/21, 36.3 v 32.1 | 5/13, 40.0 v 29.1 | 5/11, 31.3 v 28.8 | 5/8, 30.3 v 29.2 |
| Ubisoft PC players | 13/37, 48.3 | 9/21, 54.5 | 5/13, 56.0 | 3/11, 65.5 | 2/8, 52.0 |

Krafton has 11 quarters outside 2020 to 2023, one short of 12. Its positive-only version was ahead (7/11, 22.0% v 26.7%; 4/8 on the last eight) but was not the named one; PUBG is review-bombed often (29,172 negative reviews in September 2026).

## Lead

Days from the forecast date to first publication of the figure, full quarter: 11 bit median 53 since 2024, shortest 29 (first quarters wait for the fourth-quarter figure in April; 29 to 35 days); CD Projekt median 57 since 2024, shortest 56; Paradox median 28, shortest 22; Krafton 37; Pearl Abyss 41; Ubisoft 22 with one negative (figure pre-announced before the quarter ended). First two months: about 30 days more, but the miss is much worse for 11 bit (45.7% v 27.8%) and CD Projekt (78.1% v 28.9%).

## Spikes in the newest months, and the live forecasts

- Paradox: the September 2026 negative wave (above), fading in October.
- 11 bit: The Invincible, June to August 2026 (1,995 positive reviews in July against a usual 106; cause unverified). Moonlighter's fifty-fold player jump in August, which inflated the earlier player forecast, has **no** matching rise in reviews (113 against about 60), so it was not sales.
- CD Projekt: no spike flagged. The Witcher 3's reviews rose in September and October (7,926 and 10,148 positive) with about 2,000 negative each month against a usual 300.
- Ubisoft: several old games jumped in July to October 2026 (Watch Dogs 2, Ghost Recon Wildlands, Far Cry 4 and 6); Krafton: Subnautica in May 2026. Causes unverified.

**Live forecasts for Q3 2026. These are forecasts, not reported figures.**

- **CD Projekt, sales of products, due 24 November 2026: about PLN 300m to 335m** across the eight review versions on the full quarter (named version 305m). Counting October as well pushes versions up to 397m. Players gave 284m (average) to 345m (peak). Last quarter 236m; a year ago 288m.
- **11 bit, revenue, due 25 November 2026: about PLN 30m to 40m** on the four-quarter ratio (named version 37.6m; 30m with The Invincible's spike removed; 32m with October counted). The year-ago ratio versions give 50m to 55m, but that form lost before the holdout. Players gave 41m to 49m. Last quarter 25.3m; a year ago 44.1m.

## What added nothing

- **Add-ons.** Games-only and games-plus-add-ons give almost the same record, even for Paradox (23.6% v 26.5% before the holdout). Add-on reviews are few: 127,000 against 1.46 million on Paradox's games.
- **Positive-only against total:** the same, except where a review bomb hits, when total fails badly. Positive-only is the safer default going forward.
- **Last quarter's ratio:** worst or near-worst form again.
- **First two months:** worse everywhere it matters. **Quarter plus one month:** no gain except CD Projekt recently.
- **The blend** of reviews and players cleared the bars nowhere. It was ahead of both halves before the holdout for Paradox (16.6% v 19.4% for the simple forecast) but then missed by 22.8% v 11.2% on the last eight; for CD Projekt it was best outside 2020-23 (13/18, 20.0% v 31.0%) but lost before the holdout (22.0% v 15.4%).
- **Fitted models (information only):** a change model with reviews, with players, with both, with neither. None beat the hardest simple forecast on the last eight for any company. For 11 bit, reviews helped (41.6% against 65.8% with neither, last eight) but still lost to the simple forecast (35.3%).

## Unverified, limits, incidents

- **Two sittings.** An earlier run on 22 November wrote the scripts and made 485 requests before it was cut off; no choices had been frozen and the holdout had not been scored. On 23 November the scripts were checked against the design, the 68 missing add-on files (all of CD Projekt's and 11 bit's add-ons) were fetched, and the freeze and the single holdout run were done.
- **Requests.** store.steampowered.com: 553 in total (1 robots file, 544 review histograms, 8 store detail pages), all answered 200. No errors, no retries, no 429 or 403. Gaps between requests 6 to 7 seconds; one downloader at a time (a stale lock file from the first sitting was removed after the process list showed no downloader running). Add-on lists for the other paid games came from store detail pages the scouts had already saved. No other host was contacted.
- **The histogram is as of the download day.** Reviews deleted since, or from accounts since removed, are gone, so old months may be slightly lower than what was visible at the time. Unverified. Saving a monthly snapshot from now on would fix this for the future.
- When a month's count becomes visible was not measured; it was taken to be complete the day after the month ends.
- The add-on list is today's list. Free add-ons are included.
- Causes of every spike named above are unverified.
- Everything listed as unverified in `deep_results.md` (app ids from memory, scouts' reported figures, missing titles) applies here too.
- Versions: 8 candidates and 4 for the record, each at 3 timings; 1 blend; 4 fitted models. Ten figures were judged and one cleared the bars narrowly, which chance alone could give.
- No holdout row was opened or printed before the freeze in this sitting.

## Per-company verdicts for the review signal

- **11 bit studios: build with caution.** Clears every numeric bar (27/38 and 16/22 with a smaller miss, 5 of the last 8, lead 29 days or more since 2024) but only just, on eight quarters that were not a clean holdout. Needs four fresh quarters before it can be trusted. Reviews beat players since 2024 (19.5% v 33.7%).
- **CD Projekt: build with caution.** Smaller miss overall, 61% wins outside 2020-23, 5 of the last 8; lost before the holdout (3/10). No better than players. Re-score after four more quarters. Lead about 57 days.
- **Paradox Interactive: skip.** Loses to the hardest simple forecast on every view, with or without the September 2026 review bomb.
- **Krafton: promising but too few quarters to trust.** Eleven quarters outside 2020-23; the named version is level with the simple forecast, the positive-only version slightly ahead.
- **Pearl Abyss: skip.** Reviews do not track Black Desert revenue. Crimson Desert has three reported quarters.
- **Ubisoft: skip.** Better than players but with a larger miss than the hardest simple forecast on every view; the company often pre-announces the figure.

Files: `get_reviews.py`, `build_review_panel.py`, `analyse_reviews.py`, `reviews_frozen_choices.json`, `reviews_output_no_holdout.txt`, `reviews_output.txt`, `reviews_live_forecasts.csv` and the other `reviews_*.csv` tables.

## Independent review, 23 November 2026

Three reviewers tried to break this result. Every number was reproduced from the raw files, the frozen choices regenerate byte for byte, and no forecast used a figure that was not yet public. No verdict changed. What they added:

- **11 bit's result hangs on one quarter.** The bars need 27 of 38 and 16 of 22, and the record is exactly 27 and 16; two wins are by 1.4 points. Two more wins are launch quarters (Q2 2018, Q3 2024) that the forecast itself under-called by half; without them it is 25 of 36 (69%) and 4 of the last 7. Random noise of 2% in the review counts undoes the pass in about four trials of ten. Against players it was level before the last eight quarters and ahead only on them. Caution is right.
- **CD Projekt's last-eight result is one quarter.** Without Q3 2024 the last seven are 16.1% against 16.6%, and the typical (median) miss is worse than the simple forecast's (23.6% against 13.4%). The "games plus add-ons" series has no Witcher 3 expansions in it, because the store no longer lists them.
- **The CD Projekt live range above is too high at the bottom.** The Witcher 3's reviews rose in September with a free upgrade for existing owners (2,054 negative against 385 in August), which the spike rule did not flag. The honest range is about PLN 255m to 335m.
- **Valve's own file marks periods of off-topic reviews** (a `past_events` field in 29 of the 544 files), including two for Paradox: February to March 2025 and from 23 September 2026. The test did not read that field and called the cause unverified.
- **Krafton: "promising" is generous.** No version reaches 5 of the last 8. Recorded as too few quarters.
- **Positive-only counts may also change after the fact** if a reviewer flips a vote; only saved snapshots can settle that.

