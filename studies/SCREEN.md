# Cheap screen for untested ideas

Six family deep tests (refiners, store chains, Macau, Korea, Brazil, Europe) cost about 300,000 tokens each. Most failures had causes that can be seen before any data is downloaded. This screen checks each untested idea against those causes, from its row in `ideas.csv` and its sources' rows in `open-signal-sources.csv`, with no downloads. Results are in `studies/screen/screen_results.csv`.

## The checks

Each check is **pass**, **fail** or **unsure**, with a reason of a few words. Anything not confirmed from the rows is "unsure", never guessed.

1. **timing.** Pass if a useful part of the signal (about a third of the period or more: the first month of a quarter, the first weeks) is public before the company's first release of the figure. Fail only if the company publishes the actual figure (monthly sales, a trading update that states it) before any useful part of the signal exists. The last month arriving late is not a fail.
2. **segment.** Pass if the part of the company the signal covers is at least 15% of revenue. Fail below 15%. The figure to forecast is then the segment's own reported figure.
3. **directness.** How the signal relates to the figure:
   - **direct:** the source counts the reported thing itself, for this company (its stores, deliveries, players, plant output, flights).
   - **share:** the source gives a market total and the company's share must be applied (Macau gaming revenue, national chip exports).
   - **proxy:** broad attention or sector data (search interest, page views, web rank, sector job postings, weather, sentiment).
   Direct passes. Share passes if one to three companies make up most of the total or the company's share is known to be steady; otherwise unsure. Proxy fails: web attention, web rank, satellite heat, ship calls and sector postings added nothing in five tests.
4. **match.** Activity data (counts, visits, tonnes, units) must be forecasting a volume figure; price data a price or margin figure. A mismatch fails (refiners: ships and heat against a margin).
5. **booking.** Pass if the counted event is booked as the company's sale or figure at about the same time. Fail if weeks of transit, customer acceptance or stock sit between them (Brazilian exports, ASML).
6. **source access.** Pass if every needed source is free, readable by a script without a registered key, allowed by its terms, and has at least 12 periods of history. "Hand" if the owner must download it or register a free key. "Collect" if there is no history and it must be saved going forward. Known problems: Google Trends, Steam Charts and Box Office Mojo (hand); Redfin and DAT (terms forbid scripts); Korean customs detail and DART filings, US Census API (registered key); CVM Brazil (blocks scripts); Danish medicine lines (confidential); app-store ranks, website ranks, job-advert counts per company, hotel prices, review counts (no history: collect).
7. **reported history.** Pass if the company's past figures can be read by a script for at least 12 periods: US filers (SEC structured data), monthly figures on investor pages, spreadsheets. "Hand" where they are in PDFs or decks only. Fail if the company has fewer than 12 periods.

## Outcome

- **test:** passes every check, or passes all but is unsure on one. Deep-test it.
- **test with hand work:** would pass, but the owner must download a source, register a free key, or type in the company's figures.
- **collect first:** the signal is direct but has no history; add it to `studies/collector_list.csv` and test after a year of saving.
- **drop:** fails timing, segment, directness, match or booking.

Also recorded: a **priority** of 1 (strongest: direct, steady, monthly or long history), 2 or 3 among those to test, and a **family** name so ideas sharing a source are tested together.

## Notes from the first run (22 November 2026, 222 untested ideas)

- **A company with fewer than 12 reported periods** goes to "collect first": wait for the history, and save the signal meanwhile.
- **A rival's results, weather, and whole-airport or whole-port totals** were treated as proxy.
- **The screen is a judgement from each idea's notes, not a test.** A "drop" sets the idea aside and does not change its score or verdict in `ideas.csv`; it stays "Not tested". The largest group of drops (51 ideas) failed only on directness, because the signal is broad attention data. That rule rests on five tests of page views, website rank, sector job postings, satellite heat and ship calls; search interest and app rank themselves have not been tested, because they need hand downloads or have no history.
- Result: 4 test, 55 test with hand work, 28 collect first, 135 drop. Nearly every survivor needs hand work, mostly because the company's past figures sit in PDFs or the source wants a manual download.

## Notes after the first tests of screened ideas (22 November 2026)

The four ideas the screen marked "test" (no hand work) were deep-tested: three failed and one was a weak caution. Two corrections to the checks follow.

- **Booking:** money committed, orders and contract awards count as a **fail**, not a pass. They are booked as revenue over the following year or more, with no steady lag (Maximus, GEO Group).
- **Timing:** check how often the source is **published**, not how fine its dates are. Eurocontrol's file has a value for every day but comes out once a month, after most airports report.
- **What the screen cannot see:** whether the ratio between signal and figure is steady. That needs the first data check, which remains the first step of every deep test.

