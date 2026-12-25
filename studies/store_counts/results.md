# Store counts from All The Places: does the weekly count forecast reported openings?

> **Later correction ([source check of 25 December 2026](../SOURCE_CHECK_2026-12-25.md)):** Outback, Fastned and B&M are lowered to **too few quarters**. Each has only 11 quarters outside 2020 to 2023 and the rule needs 12. Their reported counts are all confirmed.

> **Independent review, 22 November 2026:** ten chains recorded here as "worth building" were reviewed; three still pass (Outback, Fastned, B&M) and seven were downgraded. The "in step" filter described below used the reported figure of the quarter being forecast, which is hindsight, and the only simple forecast was "same openings as last quarter". See `studies/REVIEW_OF_PASSES.md`.

## Verdict

**Supported for some chains, not all.** Over two rounds, 58 chains were tested. For 11 of them the store-finder count beat the simple forecast in at least 75% of the quarters it could be tested on, and it was known 16 to 45 days before the company reported. For most of the rest it was no better than a coin toss, mostly because the scraper broke, froze or changed scope, or because the chain opens so few stores that one early listing decides the result. The count can only be trusted after checking it against the company's own past figures.

- Round 1 (16 chains): the sections below.
- Round 2 (42 more chains): the section "Round 2" further down.

## What was tested

- **Question:** does the change in a chain's store-finder count over a quarter forecast the net openings (new stores minus closures) the company later reports?
- **Period:** late 2021 to September 2026.
- **Chains:** 16 listed chains in the US and Europe, chosen because All The Places has a scraper for them and the company reports a store count each quarter.

## Data used

- **All The Places** (a CSV source): the per-scraper location count from every weekly run that has a statistics file, 258 runs from 15 Nov 2021 to 14 Nov 2026, downloaded from https://data.alltheplaces.xyz/runs/history.json. This answers an open question from earlier batches: the history is about five years deep, not unknown.
- **Reported store counts** (outside the CSV): 288 values from the companies' own releases and filings, one per reporting period, with the date each was first published. Sources are listed row by row in `data/reported_a.csv` and `data/reported_b.csv`.

## Method

1. Joined renamed scrapers into one series per chain (for example `cava` and `cava_us`).
2. Dropped weeks where a scraper returned nothing, or dipped more than 30% and recovered within weeks (a broken run, not closures).
3. For each reported period end, took the store-finder count at the last good run within 21 days before it.
4. Marked a quarter "in step" when the store-finder count sat within 5% of the reported count (after the chain's usual gap) at both its start and end. Quarters outside that band are scope changes or frozen scrapers and were not used to test openings.
5. For in-step quarters, compared two forecasts of reported net openings: the store-finder change, and the simple forecast "same as last quarter's reported openings".
6. Lead: days from the period end to the company's first release of the count.

Scripts: `get_panel.py`, `series.py`, `analyse.py`. Full table: `data/summary.csv`; quarter by quarter: `data/comparison.csv`.

## Results

"Beats simple forecast" counts the in-step quarters where the store-finder change was closer to the reported openings. By chance alone you would expect about half.

| Chain | Level match (finder ÷ reported) | Quarters in step | Beats simple forecast | Typical quarterly openings | Days before company reports |
|---|---|---|---|---|---|
| Burlington Stores | 1.00 | 11 | 10 of 10 | 27 | 26 |
| Fastned (stations) | 1.00 | 14 | 12 of 13 | 11 | 16 |
| Shake Shack | 0.95 | 15 | 11 of 12 | 23 | 36 |
| Action (3i Group) | 1.00 | 10 | 7 of 8 | 82 | 39 |
| Sweetgreen | 0.82 | 12 | 8 of 10 | 6 | 40 |
| Portillo's | 1.04 | 18 | 11 of 17 | 2 | 39 |
| Dutch Bros | 1.00 | 17 | 10 of 16 | 38 | 37 |
| Wingstop (US) | 1.01 | 15 | 7 of 12 | 57 | 32 |
| Five Below | 1.01 | 18 | 8 of 16 | 49 | 32 |
| Dollar General | 0.99 | 18 | 6 of 16 | 171 | 32 |
| Chipotle | 0.99 | 16 | 5 of 13 | 58 | 26 |
| Academy Sports | 1.03 | 11 | 4 of 10 | 4 | 38 |
| Murphy USA | 0.91 | 13 | 3 of 11 | 3 | 32 |
| Zabka | 0.99 | 9 | 3 of 7 | 333 | 28 |
| Dino Polska | 1.00 | 10 | 5 of 6 | 86 | 3 |
| Greggs | 0.89 | 6 | 0 of 3 | 27 | 4 |

The 2020 to 2023 cut asked of the market studies does not apply here: the store history only starts in late 2021.

## What the numbers say

- **The level is usually right.** For 12 of 16 chains the store-finder count sits within 5% of what the company reports, and for most within 1%.
- **The change is harder than the level.** A chain opening 2 to 6 stores a quarter (Portillo's, Academy, Murphy USA, Sweetgreen) leaves little room: one store listed early or late swings the result.
- **Scrapers fail quietly.** Wingstop's count matched the company until early 2025, then crept up by about 7 a quarter while Wingstop opened about 80. Dollar General's count sat frozen at 20,505 for over a year. Burlington's and Greggs' counts halved overnight when the scraper changed. None of this shows in the store-finder data on its own; only the company's own past figures reveal it.
- **Some companies report too fast for a lead.** Dino Polska publishes its store count 2 to 5 days after each quarter and Greggs about 4 days after.
- **Small samples.** The best results rest on 8 to 13 quarters. Ten out of ten (Burlington) or 12 of 13 (Fastned) is very unlikely by chance; 8 of 10 (Sweetgreen) is suggestive, not proof.

## What this means for the company ideas

- **Worth building:** Burlington, Fastned (stations), Shake Shack, Action through 3i Group (but 3i's own update gives Action's count close to the release), Sweetgreen.
- **Build with caution:** Dutch Bros, Portillo's, Wingstop (only while the scraper keeps pace with reported openings).
- **Skip as an openings forecast:** Five Below, Dollar General, Chipotle, Academy Sports, Murphy USA, Zabka, Greggs, Dino Polska (no lead).
- **Cava:** only 6 quarters with a usable count, so not tested.
- **Chagee and Mixue:** still no scraper. Brands that do work are listed above; the same method can be run for any of the other 7,000-odd scrapers.

## Round 2: 42 more chains (20 November 2026)

### What was added

42 chains were added after a scan of all 7,208 scrapers found clean weekly series for them: US restaurants, US retail, two hotel groups and nine chains outside the US. Four collection agents gathered 738 reported counts from the companies' own releases and filings (`data/reported_c.csv` to `reported_f.csv`). The method is unchanged, with one addition: the average miss of each forecast, because a win count alone hides how far off each forecast was.

### One rule for every chain

- **Worth building:** at least 8 testable quarters, beat the simple forecast in at least 75% of them, and a smaller average miss.
- **Build with caution:** at least 8 quarters, and either beat it in at least 60% with a smaller average miss, or in at least half with an average miss at most 60% of the simple forecast's.
- **Promising but too few quarters:** fewer than 8 quarters, but beat it in at least 70%.
- **No lead:** the company publishes its own count within a week.
- **Skip:** everything else.

### Results

| Chain | Beats simple forecast | Average miss: store finder against simple forecast | Days before company reports | Verdict |
|---|---|---|---|---|
| Ross Dress for Less | 14 of 14 | 0.9 against 20.9 | 19 | Worth building |
| Outback Steakhouse (Bloomin' Brands) | 14 of 17 | 0.8 against 6.8 | 38 | Worth building |
| B&M (UK) | 13 of 16 | 2.1 against 5.4 | 18 | Worth building |
| McDonald's Japan | 12 of 15 | 3.1 against 9.6 | 40 (may be shorter, see below) | Worth building |
| Dollarama | 9 of 11 | 4.5 against 8.0 | 45 | Worth building |
| Accor (hotels) | 11 of 14 | 25.8 against 42.6 | 27 | Worth building |
| Papa John's | 11 of 17 | 11.2 against 19.4 | 39 | Caution |
| Lovisa | 9 of 13 | 13.9 against 24.5 | 26 | Caution |
| Chili's (Brinker) | 10 of 17 | 2.4 against 4.7 | 35 | Caution |
| Firehouse Subs (RBI) | 6 of 11 | 8.6 against 17.2 | 38 | Caution |
| Domino's (US) | 5 of 10 | 15.6 against 31.2 | 36 | Caution |
| Ulta Beauty | 5 of 8 | 6.9 against 10.4 | 29 | Caution |
| Leslie's | 5 of 8 | 7.0 against 26.1 | 39 | Caution |
| El Pollo Loco | 5 of 8 | 1.8 against 2.4 | 36 | Caution |
| Natural Grocers | 6 of 12 | 0.8 against 1.5 | 38 | Caution |
| Petco | 5 of 5 | 1.8 against 10.8 | 39 | Too few quarters |
| Bath & Body Works (US) | 6 of 7 | 1.6 against 13.9 | 25 | Too few quarters |
| Dick's Sporting Goods | 5 of 6 | 2.0 against 3.8 | 25 | Too few quarters |
| The Gym Group | 5 of 7 | 2.1 against 5.0 | 10 | Too few quarters |
| Sleep Number | 5 of 7 | 0.3 against 6.9 | 32 | Delisted (assets sold 31 Jul 2026) |
| Sprouts Farmers Market | 8 of 15 | 4.1 against 5.5 | 31 | Skip |
| Applebee's (Dine Brands) | 8 of 14 | 5.8 against 4.6 | 38 | Skip |
| Wendy's (US) | 8 of 14 | 41.4 against 22.3 | 38 | Skip |
| Noodles & Company | 7 of 15 | 3.2 against 5.5 | 36 | Skip |
| Cheesecake Factory | 6 of 13 | 1.4 against 1.8 | 29 | Skip |
| TJX | 5 of 8 | 37.0 against 28.5 | 18 | Skip |
| Public Storage | 5 of 11 | 19.6 against 23.8 | 30 | Skip |
| Biedronka (Jeronimo Martins) | 5 of 10 | 17.5 against 25.5 | 27 | Skip |
| Valvoline | 5 of 15 | 17.7 against 9.2 | 38 | Skip |
| IHOP (Dine Brands) | 4 of 10 | 16.6 against 9.9 | 38 | Skip |
| Pepco (brand) | 4 of 9 | 57.2 against 46.7 | 15 | Skip |
| O'Reilly Automotive | 4 of 8 | 13.5 against 21.2 | 26 | Skip |
| Warby Parker | 4 of 8 | 3.1 against 3.4 | 39 | Skip |
| Advance Auto Parts | 2 of 6 | 6.3 against 5.5 | 39 | Skip |
| Floor & Decor | 2 of 4 | 2.8 against 2.5 | 35 | Skip |
| Grocery Outlet | 2 of 4 | 7.2 against 5.8 | 38 | Skip |
| IHG (hotels) | 1 of 6 | 101 against 37 | 37 | Skip |
| Mister Car Wash | 3 of 6 | 2.3 against 8.2 | 33 | Taken private 19 May 2026 |
| J D Wetherspoon | 3 of 10 | 3.9 against 1.2 | 0 | No lead |
| Domino's Pizza Group (UK) | 2 of 4 | 3.2 against 4.2 | 1 | No lead |
| Abercrombie & Fitch | 0 of 1 | | 32 | Not testable (store finder counts franchise stores) |
| Dave & Buster's | 2 of 3 | | 41 | Not testable (brand count rarely reported) |

The full numbers, including the level match and the number of in-step quarters, are in `data/summary.csv`.

### What round 2 adds

- **Off-price retail works best.** Ross (14 of 14) joins Burlington (10 of 10). Both chains open stores in steady batches and keep their store finders exact.
- **The store finder usually misses by less, even when it does not win more often.** For Domino's, Firehouse, Leslie's and Natural Grocers it won only about half the quarters, but its average miss was about half the simple forecast's: the simple forecast misses badly in lumpy quarters, while the store finder misses by a few stores every quarter.
- **Scope breaks are the main failure.** TJX's scraper added a whole region in late 2024, Wendy's added international restaurants in 2026, IHOP jumped in 2024, and Public Storage added managed sites. The in-step check drops those quarters, but it leaves fewer to test.
- **Hotels split.** Accor's network count worked (11 of 14). IHG's scraper broke repeatedly (1 of 6).
- **Mature chains with tiny net change** (Cheesecake Factory, Warby Parker, Noodles) give the method nothing to work with.

### Cautions specific to round 2

- **McDonald's Japan:** the lead uses quarterly results dates. The company may publish a monthly store count earlier, which would shorten the lead; this was not checked.
- **Release-date counts:** some Lovisa and Wetherspoon values are counts "as at" the release day, so those periods correctly show no lead.
- **Reported scope changes:** Applebee's and IHOP switched to totals including international from 2026. Firehouse switched from global to US and Canada in late 2022. Dollarama's total includes Australia from 2025, so its Canada-only figure was used.
- **Sourcing:** almost all values come from SEC filings or the companies' own releases. Some Biedronka values come from Polish press coverage. Petco and Leslie's gave only rounded counts in many releases, so they have gaps.
- **Delisted companies:** Sleep Number and Mister Car Wash were tested, but no idea rows were added for them.

## How to use it each quarter

1. Run `get_panel.py`, `series.py` and `analyse.py` after the quarter ends.
2. Check that last quarter's store-finder change matched what the company reported. If it did not, treat this quarter's count as broken.
3. If it did, use this quarter's change as the forecast of reported net openings.

## Limits and next steps

- Openings are not revenue. A good openings forecast helps most for chains whose growth is mainly new stores (Dutch Bros, Shake Shack, Burlington, Action).
- The 5% band and the 21-day window are method choices.
- More chains can be added by listing them in `series.py`; the panel already holds all 7,208 scrapers.
- In `ideas.csv` the five scores do not include the test result, so a store-count row that failed the test can still rank high. Read the `test result` column first.
