# Signal Generator

Can free, public data forecast a listed company's reported results before the company reports them?

This repository holds 429 forecasting ideas built from a list of 3,190 sources (2,489 of data and 701 tools; nearly all free, and the 35 paid ones are listed for reference only), and the results of testing 247 of them on real data. The tests were six market studies, a store-count test on 58 chains, company-by-company tests of ten of the highest-ranked ideas, a series of one-at-a-time tests, and deep tests of 78 companies and families. Every result first recorded as a pass was then reviewed independently, and 9 of 26 now stand. A [source check on 25 December](studies/SOURCE_CHECK_2026-12-25.md) confirmed seven older ones and lowered four others that had too few quarters. Signals that measured the company's own activity directly, such as its deliveries, its exports or its stores, worked far better than signals measuring a whole market. Where a signal failed, the cause was usually one of seven patterns, set out under [Why ideas failed](#why-ideas-failed).

Findings as of 26 December 2026. Nothing here is investment advice.

## Independent review, 22 November 2026

Every idea recorded as "passed" was given to independent reviewers whose job was to break it (31 reviews in all). **Of 17 passes, 6 stand and 11 were downgraded.** Details and reasons are in [studies/REVIEW_OF_PASSES.md](studies/REVIEW_OF_PASSES.md).

- **Still passed:** Boeing and Airbus (deliveries by model forecast aircraft revenue), SK hynix (Korea's chip exports forecast its revenue), and scraped store counts for Outback, Fastned and B&M (forecasting openings).
- **Downgraded to caution or "too few quarters":** Volkswagen, Sands China, Okuma, CEZ, and seven store-count chains (Ross, Burlington, Dollarama, Accor, McDonald's Japan, Sweetgreen, Shake Shack).
- **Why:** no test used data from its own future. The faults were a simple forecast that was too easy to beat, a store-count filter that dropped quarters with hindsight, and company disclosures the tests had missed (Ross announces openings by press release; CEZ's plants post output daily).

**Later change, 25 December 2026:** Airbus, Outback, Fastned and B&M were lowered to "too few quarters" by the [source check](studies/SOURCE_CHECK_2026-12-25.md): each has 11 quarters outside 2020 to 2023 and the rule needs 12.

The rest of this page gives the reviewed verdicts. Where a table shows a result that was first recorded as a pass, it says so.

## Findings in brief

- **Nine ideas pass, and they are all the same kind of signal:** a public count of the company's own activity (or, for COSCO SHIPPING, its subsidiary's), closely tied to the reported figure, with a ratio to the reported figure that moves only a few percent a quarter.
  - Boeing's monthly deliveries by model, weighted by aircraft price, forecast its commercial aircraft revenue about 15 days before results: 26 of 31 quarters outside 2020 to 2023 against the hardest simple forecast.
  - Korea's monthly chip exports times SK hynix's ratio to them last quarter forecast its revenue: 22 of 23 quarters outside 2020 to 2023 against the hardest simple forecast found, and 8 of the last 8.
  - Eurocontrol's free daily flight counts forecast Ryanair's monthly guests (29 of 35 months from 2024 on, miss 0.58% against 2.14%) and Wizz Air's monthly seats (30 of 35, 0.63% against 3.17%), with the last three days of each month left out.
  - Three companies' own sales notices forecast their revenue: TVS Motor's monthly motorbike sales (23 of 29 quarters, miss 1.7% against 6.3%), Dom Development's flats handed over (28 of 31, 8.0% against 31.0%), and Geely's monthly vehicle sales (25 of 30, but only 3 of the last 8 against a growth forecast).
  - COSCO SHIPPING's subsidiary OOCL reports its revenue early, and that forecast the parent's revenue in 21 of 28 quarters (miss 3.5% against 10.3%), with one win to spare.
  - Meridian Energy's monthly table of volumes, prices and costs gives its half-year energy margin about 40 days early: 12 of 14 half-years (miss 0.8% against 7.0%). This is almost all bookkeeping: simply adding up the table does about as well as our formula.
- **Four good records are one or two quarters short.** Airbus's deliveries (9 of 11) and scraped store counts for Outback (10 of 11), B&M (8 of 10) and Fastned (8 of 11) win often, but 12 quarters outside 2020 to 2023 are needed. Airbus also needs permission for its files.
- **Store counts look promising for 3 of 58 chains, not 11.** The first test compared only with "same openings as last quarter" and dropped quarters where the scraped count disagreed with the reported one, which is hindsight. Seven of the ten reviewed passes were downgraded. The other 48 chains were tested the same way and not reviewed; their verdicts can only be weaker than recorded.
- **Four other first passes were downgraded.** Volkswagen has 11 quarters outside 2020 to 2023 where the rule needs 12. Sands China and Okuma lost their win rate against "same as last quarter". CEZ's own power plants post nuclear output every working day, so that signal has no lead.
- **Many tested ideas cut the average miss without winning reliably.** 106 of the 247 tested are recorded as "caution": typically the signal is closer on average but beats the simple forecast in fewer than 70% of quarters, or only in the 2020 to 2023 swings.
- **Market-wide signals were mostly weak.** Five of the six market studies found little or no link, and the sixth explained the price level but not its timing. In four, most of the link came from the 2020 to 2023 crisis years or from one disaster year.
- **A signal that only confirms what a company already announced is worth nothing.** Neste's refinery shutdowns showed clearly in port traffic, but every one had been announced months earlier.
- **Failed ideas are demoted.** A failed test subtracts 4 points from an idea's score and a "caution" result subtracts 1, so the ranking in `ideas.csv` reflects the evidence.

## Live forecasts

Forecasts for October to December 2026 are being saved before 32 main lines of company results come out, each against a benchmark fixed in advance. The results are collected in [studies/scoreboard/SCOREBOARD.md](studies/scoreboard/SCOREBOARD.md); the [rules](studies/scoreboard/RULES.md) were fixed on 23 December 2026. Two earlier live forecasts, for the game makers CD Projekt and 11 bit studios, both lost.

## Ideas waiting to be tested

A further 674 ideas, nearly all mixing several signals, are in six lists, each with a suggested order: [the first round, 239 ideas](studies/idea_scout/STOCKPILE_2026-12-24.md), of which twenty have since been tried, [the second round, 207 ideas](studies/idea_scout/STOCKPILE_ROUND2_2026-12-24.md), of which six have since been tried, [the third round, 100 ideas](studies/idea_scout/STOCKPILE_ROUND3_2026-12-24.md), of which six have also been tested, [the fourth round, 121 ideas](studies/idea_scout/STOCKPILE_ROUND4_2026-12-24.md), of which three have also been tested, [the fifth round, 29 ideas on margins and whole-company revenue](studies/idea_scout/STOCKPILE_ROUND5_2026-12-26.md), of which fifteen have been tried, and [the sixth round, 28 ideas with a check of factories and a reservoir from space](studies/idea_scout/STOCKPILE_ROUND6_2026-12-26.md), none tested yet. They are not counted in `ideas.csv` until they are tested.

## What we did

1. **Gathered ideas.** We started from a list of free data sources, now 3,190 entries in 27 categories (`open-signal-sources.csv`), of which 701 are tools for finding and handling data. Paid entries are never used as a signal. Each idea pairs one or more sources with one listed company and one figure that company reports.
   - Only sources whose cost is Free, Free account or Freemium were used.
   - Each idea was checked against the source's own "Watch out for" and "Terms" notes.
   - Tickers, reporting dates and company events were checked by web search, and anything not confirmed is marked "unverified".
2. **Scored and ranked them.** Each idea has five scores from 1 to 5:
   - **lead:** how many days before the company's own release the signal is known;
   - **share:** how much of the company the signal covers;
   - **quarters testable:** how much history there is to test on;
   - **access** and **ease:** how easy the data is to get and use.

   An exposure flag marks ideas where the signal covers only a small part of the company. A lead flag marks ideas where the company reports first.
3. **Wrote build pathways.** A short, step-by-step plan for each idea is in the `pathways*.md` files.
4. **Rejected only what could not be built.** 81 ideas were set aside at first; 72 came back when the rule changed to "reject only ideas that need paid data, involve an unlisted company, or are impossible with free data". The 9 that stay rejected are in `rejected.csv` with reasons.
5. **Tested on real data.** We ran six market studies and a store-count test on 58 chains, all on free data. Each test has its own folder under `studies/`, with the scripts that downloaded and analysed the data and a plain-language `results.md`.
6. **Tested the top-ranked ideas one by one.** For ten of the highest-ranked untested ideas we collected the company's reported figure for every quarter we could find, usually back to 2015 and at least 12 periods.
   - Each idea was forecast quarter by quarter, using only data public before each release.
   - Each forecast was scored against the simple forecast.
   - Each test was run with and without 2020 to 2023, and checked for any earlier company disclosure.

   The method is in [studies/COMPANY_TEST_BRIEF.md](studies/COMPANY_TEST_BRIEF.md).

## What the tests found

| Test | Question | Verdict | Why |
|---|---|---|---|
| 1. Pests and diseases | Do outbreak reports move commodity prices? | Weak | Months with heavy bird flu hen losses were followed by egg prices up 15.4% over 3 months, against 0.5% otherwise, but the effect is not reliable without 2022-23. First detections predicted nothing. Swine fever had no reliable effect on pork prices. |
| 2. Crop conditions | Does July crop condition predict corn yield? | Weak in Iowa, useful nationally | It explains 65 to 68% of yield misses for Illinois and the US, and 35 to 55% without the 2012 drought. In Iowa it explains only 5% without 2012. |
| 3. Gas storage | Does how full European gas storage is explain gas prices? | Level yes, timing no | Outside 2020-23 the storage gap explains about half the price level (R² 0.45), but none of the month-to-month moves. |
| 4. Rig count | Do drilling rigs still lead oil output? | Weak since 2019 | Rigs led output by 6 to 9 months in 2012-18. Since 2019 they explain 3% or less of US crude output changes, because each rig now drills far more. |
| 5. German truck toll | Does truck mileage track industrial production? | Weak | The monthly correlation is -0.02 without 2020-23, and mileage adds nothing beyond a standard business survey. |
| 6. Baltic shipping | Do drops in tanker traffic reveal refinery problems? | Not supported | Tanker calls at Neste's main port fell 44 to 46% in each big shutdown, but all three were announced months ahead. |
| 7. Store counts | Does a chain's weekly store-finder count forecast the openings it reports? | Works for 3 of 58 chains after review | See below. |

R² is the share of the variation the signal explains (0 is none, 1 is all). A correlation near 0 means no link.

### Store counts in detail

All The Places scrapes the store finders of about 7,200 chains every week and publishes a count per chain, going back to November 2021. For each chain we compared:

- the change in its store-finder count over each quarter;
- against a simple forecast, "same openings as last quarter";
- with both checked against the net openings the company later reported (1,026 reported counts from the companies' own releases and filings).

**The first result and what the review changed.** The test first recorded 11 chains as "worth building". It had two faults:

- The only simple forecast was "same openings as last quarter", which is easy to beat. The review added "same quarter a year ago" and "the average of the last four quarters".
- A quarter was tested only if the scraped count was "in step" with the reported count for that same quarter. So a quarter was dropped exactly when the scraper turned out wrong.

**The three chains that passed the November review** (lowered to "too few quarters" on 25 December; the scores below include 2022 and 2023)

| Chain | Against "same openings as last quarter" | Against the harder simple forecasts | Days before the company reports |
|---|---|---|---|
| Outback Steakhouse (Bloomin' Brands) | 14 of 17 | 13 of 14 against "same quarter a year ago" | 35 or more |
| Fastned (charging stations) | 12 of 13 | 11 of 13 against a four-quarter average; 9 of 13 against "same quarter a year ago" | 7 to 16 |
| B&M (UK) | 13 of 16 | 10 of 13 against both | as few as 7 |

None of the three had a quarter dropped by the filter. All three open only a few locations a quarter (Outback about 2, B&M about 5), and Fastned's misses have grown in its last three quarters.

**The eight first recorded as passes and now lower**

| Chain | First result | Now | Why |
|---|---|---|---|
| Ross Stores | 14 of 14 | Caution | Ross announces each batch of openings by press release before the quarter ends |
| McDonald's Japan | 12 of 15 | Caution | The company publishes its restaurant count monthly; the lead is about a week, not 40 days |
| Dollarama | 9 of 11 | Caution | 5 of 11 against "same quarter a year ago"; three quarters with a broken scraper were dropped with hindsight |
| Accor (hotels) | 11 of 14 | Caution, close to skip | Larger average miss than a four-quarter average of its own openings |
| Sweetgreen | 8 of 10 | Caution | Latest quarter dropped with hindsight; the scraper listed about 82% of restaurants |
| Shake Shack | 11 of 12 | Caution | Two failed quarters dropped with hindsight; the scraper has been broken since October 2026 |
| Burlington Stores | 10 of 10 | Too few quarters | Only 10 quarters; the one where the scraper broke was dropped with hindsight |
| Action, owned by 3i Group | 7 of 8 | Caution (not reviewed) | 3i publishes Action's store count close to its own results |

Twelve more chains were mixed from the start, marked "build with caution": Dutch Bros, Portillo's, Wingstop, Papa John's, Lovisa, Chili's, Firehouse Subs, Domino's US, Ulta Beauty, Leslie's, El Pollo Loco and Natural Grocers. These and the failed chains were tested with the same filter and the same single simple forecast and were not reviewed, so their verdicts can only be weaker than recorded.

Full results by chain, as first recorded, are in [studies/store_counts/results.md](studies/store_counts/results.md).

### Ten company tests

| Company | Figure | Free signal | Verdict | Key numbers |
|---|---|---|---|---|
| Airbus | Commercial aircraft revenue | Its own monthly deliveries, weighted by model price | Too few quarters (lowered on 25 December 2026; it was a pass) | Won 22 of 25 quarters against the harder simple forecast, "same as a year ago" (miss EUR 584m against 1,839m), and 6 of the last 8. The lead is 16 to 20 days, and every analyst reads the same file. |
| CEZ | Nuclear generation | Czech nuclear output from Energy-Charts | No lead (first recorded as worth building) | The signal matched in 33 of 34 quarters, but CEZ's own power-plant bulletins give year-to-date nuclear output every working day, so the company publishes the figure itself the morning the signal completes. |
| PBF Energy | Refining margin per barrel | EIA crack spreads (the gap between fuel and crude prices) | Caution | Average miss 40% smaller, but won only 21 of 39 quarters. |
| CF Industries | Urea selling price | World Bank urea price | Caution | Average miss 30% smaller, but won 20 of 36 quarters; it overshoots in US summers. |
| Galaxy Entertainment | Gaming and net revenue | Macau monthly gaming revenue | Caution | Won 23 of 30 quarters, but only 7 to 9 of 14 without 2020-23, because Galaxy's market share moves. |
| Avis Budget Group | Americas revenue per rental day | US car rental price index | Caution | Won 25 of 39; most of the edge came from the 2020-22 price swings. |
| EVgo | New charging stalls | US government station database | Caution | Won 9 of 13, but today's database is a re-dated snapshot, and counts as they stood at the time did worse. |
| Builders FirstSource | Net sales growth | US single-family housing starts | Skip | Lost in every version, even after removing acquisitions and lumber prices. |
| Far East Hospitality Trust | Revenue per available room | Singapore hotel statistics | Skip | The quarter's last month comes out after the trust reports; the first two months did not beat the simple forecast. |
| Cameco | Realised uranium price | Uranium spot and long-term prices | No lead | Cameco's own published price-sensitivity table forecast the price better than the free signal did. |

Each company's folder is `studies/c_<company>/`, with its scripts, the reported figures and their sources in `reported.csv`, and a `results.md`.

### Deep tests: combinations and machine learning

Each idea is now being taken through a fixed five-stage protocol ([studies/DEEP_TEST_PROTOCOL.md](studies/DEEP_TEST_PROTOCOL.md)): the solo signal, at least three combinations with related signals, then ridge, lasso, tree, forest and boosting models, with the last eight quarters held out and scored once. The plan for all 343 ideas is in [studies/deep_test_plan.csv](studies/deep_test_plan.csv), and results are logged in [studies/DEEP_TEST_LOG.md](studies/DEEP_TEST_LOG.md).

| # | Company | Deep verdict | What happened |
|---|---|---|---|
| Pilot | PBF Energy | Caution: no edge | Seven combinations and six model types did no better than the plain crack spread. The model picked before the holdout was 10% better before it and 30% worse on it. |
| 1 | Airbus | Worth building | The plain delivery signal passed the holdout (6 of 8 quarters). No combination or model was reliably better, and price weights added nothing over a plain delivery count. |
| 2 | CEZ | Generation: caution. Profit: skip | Grid data times CEZ's latest share of each source halved the miss on total generation but won only 10 of 15 quarters outside 2020-23. For profit, free market data lost to the simple forecast and to CEZ's own outlook. |
| 3 | Seven US refiners, pooled, with alternative data | Family: caution | One crack-spread model across all seven cut the miss to 3.21 against 5.13 dollars a barrel and called the direction 77% of the time, as early as 60 days before results. Tanker calls and satellite heat tracked how much the refineries ran but added nothing to a margin forecast, because a margin is a price figure. |
| 4 | 48 US store and restaurant chains, pooled, with alternative data | Family: skip | Wikipedia views, website rank, scraped store counts and job postings did not forecast revenue growth: none tracked it (correlations of 0.18 or less) and none improved a small model built on official retail statistics. That model itself only edged the simple forecast (2.94 against 3.06 points of growth on the last eight quarters, winning half of them). Only Casey's and Murphy USA cleared every bar, because their sales follow the petrol price. |
| 5 | Six Macau casino operators, pooled, with alternative data | Family: caution; the solo signal is the one to keep | Macau's monthly gaming revenue times each operator's share last quarter held up across all six (33 of 46 on the last eight quarters, miss 5.4 against 9.9 points of growth, direction right 95% of the time). Nothing forecast how shares move: the high-roller and mass-market split, visitor arrivals by border gate, Wikipedia views of each resort and rivals' earlier results all added nothing. On review, the solo signal for Sands China lost its win rate against "same revenue as last quarter", which this test had not scored. |
| 6 | Korean exporters (SK hynix, Samsung memory; Samyang, APR and Hyundai not testable) | SK hynix: passed (confirmed on review) | Korea's monthly chip export value times SK hynix's ratio to it last quarter beat "same growth as last quarter" in 30 of 38 quarters (7 of the last 8), and the hardest simple forecast the reviewers found in 33 of 38 (8 of the last 8, miss 11.4 against 33.4 points of growth). It still did with a month of the quarter missing. Noodles, cosmetics and cars could not be tested: Korean filings and detailed customs data need registered keys. |
| 7 | Six Brazilian exporters (Suzano, Minerva, Klabin, CSN Mineração, Vale, Sigma Lithium) | Family: skip | Brazil's customs tonnes track these companies over a year but not quarter by quarter: cargo is counted when it leaves port and booked as a sale weeks later, so the link moves 7 to 13% a quarter. The customs forecast lost to "same as a year ago" on the last eight quarters (12.4 against 9.6 points of growth). Suzano and Minerva are recorded as caution. |
| 8 | European exporters (ASML, Ferrari; Mowi, Novo Nordisk and Rémy Cointreau not testable) | Family: skip | European customs data arrives too late and tracks too loosely: the quarter's last month is published after each company reports, and the link to the reported figure moves 12 to 17% a quarter. Dutch machine exports only matched the simple forecast for ASML (26.7 against 27.2 points of growth); Italian car exports lost for Ferrari. Denmark keeps its medicine exports confidential. |
| 9 | Car registrations (Volkswagen, Tesla; Polestar, BMW, Renault and NIO not testable by script) | Volkswagen: too few quarters (first recorded as passed); Tesla: skip | Europe-wide registrations of Volkswagen's brands forecast its Western Europe deliveries in 19 of 25 quarters (7 of the last 8, miss 1.0 against 3.4 points of growth), three weeks ahead, using the first two months of each quarter. On review it has 11 quarters outside 2020 to 2023 where the rule needs 12, and the last eight were scored twice; the quarter due in January 2027 would settle it. For Tesla they failed: its European cars arrive mostly in the quarter's last month. Twelve of Volkswagen's quarters were read from its interim reports through a paid document service; the signal itself is free. |
| 10 | Seven ideas unblocked by reading company figures through a paid document service (signals still free) | 3 caution, 1 too few quarters, 2 skip, 1 not testable | Norway's weekly salmon exports for Mowi, French cognac exports for Rémy Cointreau and Korea's noodle exports for Samyang Foods each beat the simple forecast on average, but not reliably or on short histories. Europe-wide registrations look promising for Renault on 15 quarters. German registrations failed for BMW's electric cars, and Korea's cosmetics exports failed for APR: in both the signal's share of the company's figure swings about 15% a quarter. |
| 11 | Seven US federal contractors, pooled (Maximus, GEO Group and peers) | Family: skip | Money the government commits to a contractor does not forecast its quarterly revenue: it is committed in lumps and billed over a year or more. A model with the commitments scored the same as one without (3.79 points of growth either way). |
| 12 | Seven airport operators, pooled (Aena, Athens and peers) | Aena: skip; Athens: weak caution | Flight counts match the airports' own figures exactly, but the free official file is published monthly, after most airports report their passengers. A seasonal version of the forecast won 58 of 84 months in the final year across all seven airports; it was not the forecaster named in advance, and a lead would need a daily count collected from an open aircraft tracker. |
| 13 | Boeing | Passed | Deliveries by model, weighted by price, forecast Commercial Airplanes revenue in 39 of 47 quarters and 7 of the last 8 against the harder simple forecast (miss $190m against $1,882m), a median 15 days before earnings. The same idea passed for Airbus. Three independent reviewers confirmed it. |
| 14 | Rio Tinto | Caution | Tonnes leaving its two iron ore ports forecast shipments within about 1.2 million tonnes on 82, but won only 5 of the last 8 quarters; the gain comes from the few big-move quarters, and recent ship data looks undercounted. |
| 15 | Cheniere | Caution | The US government's list of gas cargoes by terminal tracks Cheniere's volume almost exactly, but most of the gain over the simple forecast is knowing when new production units started, which is public. |
| 16 | Six game companies, pooled, on Steam player counts (Paradox, CD Projekt, 11 bit studios, Pearl Abyss, Krafton, Ubisoft) | Caution for the three that sell paid PC games; skip or too few quarters for the rest | The number of people playing is activity, and a paid game's revenue is new copies sold, so plain player counts did little. CD Projekt was the best: 6 of the last 8 quarters (miss 17.5% against 21.7%), but it had lost before those quarters. Paradox and 11 bit showed no edge since 2024. Steam players did not forecast revenue for free-to-play games (Krafton, Pearl Abyss) or for Ubisoft, which sells mostly on its own launcher and consoles. Three independent reviewers reproduced every number and lowered three of the verdicts. Review counts from the Steam store, tested the next day as a stand-in for copies sold, carried the same information as player counts and changed no verdict. |
| 17 | Airlines on flight counts: Ryanair, Wizz Air, easyJet and Lufthansa in Europe; Southwest and five peers in the US | Ryanair, Wizz Air and Southwest: caution; easyJet and Lufthansa: too few quarters | A count of an airline's own flights forecasts its flights, seats or trips almost exactly (misses of 0.1% to 0.7%), and whole-airport totals do not. What limits it is the lead. Ryanair and Wizz Air report two to five days after month end, so a free daily file from Europe's air traffic manager leaves about a day, and that day is assumed, not measured. The US file is exact but arrives 30 to 104 days late, so only part of a quarter is public before Southwest reports; from that part it won 11 of 15 quarters, exactly the bar. easyJet (23 days of lead) and Lufthansa (30 days) have too few quarters on file, and easyJet's own seat guidance is nearly as good. Ryanair and Wizz Air seats were first recorded as passes and lowered by the independent review. |
| 18 | Eurocontrol's daily files again: the four European airlines and seven airport operators, with the last days of each period left out | Ryanair guests and Wizz Air seats: passed (confirmed on review); easyJet and Lufthansa: too few quarters; Athens, Aena, Fraport and Vienna: caution | Replaces the European verdicts in rows 12 and 17. The source turned out better than first recorded: its history goes back to 2020, it updates at weekends, and it has a daily airport file. Missing the last three days costs little: Ryanair won 29 of 35 months from 2024 on and Wizz Air seats 30 of 35. Wizz Air passengers stay at caution, because a flight count cannot see how full the planes are. Airports cut the miss but win under 70% of months. See [studies/f_eurocontrol/results.md](studies/f_eurocontrol/results.md). |
| 19 | More airlines on Eurocontrol's daily file: Icelandair, Finnair, Norwegian, TUI, Jet2 | Icelandair: caution; TUI: not testable (no form fixed in advance; corrected 18 Dec); Jet2: not testable yet; Finnair and Norwegian: failed | Counting flights works when an airline fills its planes about equally well every month. Icelandair meets every bar, but only just, and its edge has nearly gone since June 2026. At Finnair and Norwegian how full the planes are moves more than the number of flights, and "same growth as last month" is as good. See [studies/f_airlines_more/results.md](studies/f_airlines_more/results.md). |
| 20 | Verbund on Austria's hydropower output (Energy-Charts) | Caution | Austria's output misses Verbund's quarterly hydropower by about 5%, against 12% to 14% for simple forecasts, and is known 5 to 11 weeks before results. It wins 31 of 40 quarters, but only about 60 to 70% in years with normal water; the margin comes from droughts and floods. See [studies/c_verbund/results.md](studies/c_verbund/results.md). |
| 21 | Hexcel on Airbus and Boeing deliveries | Failed | Deliveries won 5 of 30 quarters, missing by three times as much as a simple forecast. Hexcel ships material months before aircraft are delivered, and its customers' stock changes swamp the link. See [studies/c_hexcel/results.md](studies/c_hexcel/results.md). |
| 22 | Suburban Propane on cold weather (NOAA propane-weighted heating degree days) | Caution, weakly | Weather cut the average miss of winter propane gallons (5.4% against 7.5%) but won only 15 of 27 winters and 2 of the last 8: the fit learned an old volume decline that has since eased. Numbers corrected at the 18 Dec audit. See [studies/c_suburban_propane/results.md](studies/c_suburban_propane/results.md). |
| 23 | Genting Singapore on Singapore's visitor arrivals | Failed | Arrivals won 3 of 11 quarters from 2024; revenue moves with a few big gamblers and their luck, not with tourist numbers. See [studies/c_genting_singapore/results.md](studies/c_genting_singapore/results.md). |
| 24 | Mid-America Apartment Communities on Zillow asking rents | Failed | The rent index followed the 2021-22 boom but won 2 of 11 quarters since 2024 and none of the last 8: MAA's lease pricing has a winter dip and is half renewals, which asking rents do not see. See [studies/c_maa/results.md](studies/c_maa/results.md). |
| 25 | Orsted on national offshore wind output (Energy-Charts, Elexon) | Not testable (corrected 18 Dec) | The signal fixed in advance could not be built cleanly: free UK offshore data breaks in 2022. A side check on Denmark, Germany and the Netherlands won 1 of 11 quarters from 2024, because national output grows with every company's farms. See [studies/c_orsted/results.md](studies/c_orsted/results.md). |
| 26 | Antofagasta on the World Bank copper price | Failed (corrected 18 Dec) | The fixed method won 8 of 19 years once the same year's half-year price was counted as a simple forecast. A side version fixed in advance, which adds the year's change in copper price for sales not yet settled, missed by 1.3% and won 14 of 14, but was not the main form; it is now tested forward. See [studies/c_antofagasta/results.md](studies/c_antofagasta/results.md). |
| 27 | Adani Power on India's daily generation report (Central Electricity Authority) | Caution, close to worth building | Adani's own plants in the free daily report, times last quarter's ratio of units sold to that sum, forecast quarterly units sold in 26 of 29 quarters (miss 1.9% against 14.4%), 11 of 14 outside 2020 to 2023 and 6 of the last 8, about three weeks before results. Held at caution because three of the last eight quarters were seen before the method was fixed, and whether a half-owned plant is in the figure is unverified; three reviewers agreed. Re-scored on the next three quarters from January 2027. See [studies/c_adani_power/results.md](studies/c_adani_power/results.md). |
| 28 | Eneva on Brazil's grid operator's hourly plant output (ONS) | Caution, close to worth building | The free hourly output of Eneva's own gas and coal plants, times last quarter's ratio, forecast its quarterly thermal generation in 36 of 37 quarters (miss 2.3% against 53% for the best simple forecast), 21 of 21 outside 2020 to 2023 and 8 of the last 8, 11 to 15 days before Eneva's operational release. Held at caution because three of the last eight quarters were seen before the method was fixed, and the monthly files are rewritten for a month after release, so release-day values are unverified; three reviewers agreed. See [studies/c_eneva/results.md](studies/c_eneva/results.md). |
| 29 | Norsk Hydro on the World Bank aluminium price | Caution | The free monthly aluminium price, delayed as Hydro says and adjusted for its disclosed hedges, missed Hydro's realised price by 0.74% against 4% for forecasts from its past figures (37 of 40 quarters outside 2020 to 2023). But Hydro's own advance booking, published five weeks earlier, misses by only 2%: against it the method won 31 of 41, a pass that hangs on one quarter and on choices made after seeing some data. It is Hydro's own recipe, not a market edge. See [studies/c_norsk_hydro/results.md](studies/c_norsk_hydro/results.md). |
| 30 | Union Pacific, CSX and Norfolk Southern on their own weekly carloads (STB) | Caution for all three | Carloads times last quarter's revenue per car, with a fuel term, roughly halved the miss of 'same as last quarter' on revenue but won only 14, 16 and 16 of 22 quarters outside 2020 to 2023. Every quarter had been seen before the method was written, and no unseen record exists: the railroads' weekly filings before 2017 have no carloads. See [studies/c_rail_panel/results.md](studies/c_rail_panel/results.md). |
| 31 | MARA on its own mining pool's blocks on the bitcoin blockchain (mempool.space) | Caution, close to worth building | The rewards of the blocks MARA's own pool found, times last month's ratio, forecast its monthly bitcoin produced in 20 of 21 months from 2024 (miss 1.5% against 15%) and 8 of the last 8, hours to days before each release. Held at caution because two of the last eight months were seen before the method was fixed; MARA stopped monthly releases after September 2025, so the next test is on its quarterly figure. Three reviewers agreed. See [studies/c_mara/results.md](studies/c_mara/results.md). |
| 32 | Orsted on Elexon's metered output of each of its British wind farms | Failed for the method fixed in advance; corrected count under forward test | Weighted by Orsted's ownership share, the count matched its UK generation within about 1% until 2024, then ran 22% low when Orsted began counting several farms at its accounting share (2 of 11 quarters). Weighted the way Orsted itself counts, it missed by 0.8% and won 8 of the last 8, but that was chosen after reading the definition. See [studies/c_orsted_farms/results.md](studies/c_orsted_farms/results.md). |
| 33 | Malta International Airport on its own monthly passenger notices | Failed | Last year's revenue for the half, scaled by passenger growth and by the last half's change in revenue per passenger, won 8 of 16 halves outside 2020 to 2023 against 'same half a year ago times the last half's growth' (miss 3.55% against 3.68%). Passengers alone did better (10 of 16, miss 2.78%) but were not the method fixed in advance. Half-year revenue before 2019 had to be read from archived interim reports. See [studies/c_malta_airport/results.md](studies/c_malta_airport/results.md). |
| 34 | Millat Tractors on PAMA's monthly count of its tractor sales | Caution, close to worth building | Millat's own tractor dispatches, times last year's sales per tractor and last quarter's change in it, beat the best simple forecast in 50 of 53 quarters outside 2020 to 2023 (miss 5.9% against 36%) and 44 of 45 before the last 8. Held at caution: 5 of the last 8 quarters were seen before freezing, one last-8 win hangs on a merger restatement, and PAMA's posting date is assumed. Three independent reviewers agreed. See [studies/c_millat/results.md](studies/c_millat/results.md). |
| 35 | Canadian Pacific Kansas City on its own weekly revenue ton-miles | Caution | The railway's weekly ton-miles times last quarter's revenue per ton-mile, with a fuel and a US dollar term, beat 'same as last quarter' in 10 of 15 unseen quarters of Canadian Pacific alone in 2016 to 2019 (miss 4.74% against 5.72%), one short of the bar (in Q3 2018 CP had pre-announced revenue before the weekly figures were complete). One quarter missed by 37% because the fuel term's fixed $2.00 blows up when diesel is near $2; the plain ton-mile ratio won 12 of 15 but was not the fixed method. After the 2023 merger: 9 of 11 (1.53% against 4.57%), but those quarters were seen. An additive fuel term that cannot blow up, fixed afterwards, would have won 11 of 15 (1.60%), but that is hindsight; the forward test of Q4 2026 scores both forms. See [studies/c_cpkc/results.md](studies/c_cpkc/results.md). |
| 36 | Indus Motor on PAMA's monthly count of its Toyota sales | Caution | Indus's own locally built Toyotas (cars plus 2.2 x Fortuner and pickups), times last year's sales per unit and last quarter's change in it, beat 'same as last quarter' in 19 of 26 quarters outside 2020 to 2023 (miss 7.4% against 14.4%) and 5 of the last 8. It just meets the bar, but one quarter won by 0.46 points carries it, a weight of 2.4 instead of 2.2 fails, and imported cars and parts (3.5 to 12% of sales) are invisible to PAMA. Forward test of Q4 2026 ready. See [studies/c_indus/results.md](studies/c_indus/results.md). |
| 37 | Hong Kong Exchanges and Clearing on its own turnover and HIBOR | Skip | HKEX's daily turnover times last quarter's fees, plus margin-fund income scaled by HIBOR, plus other lines from a year earlier, beat 'same as last quarter' in 8 of 15 quarters outside 2020 to 2023 with a miss only 6% smaller, and 4 of 11 on unseen quarters. A simpler turnover-only side form did better (24 of 37) but cannot decide. Access rests on HKEX's written permission, reported by the owner. See [studies/c_hkex/results.md](studies/c_hkex/results.md). |
| 38 | DraftKings on state regulators' gaming revenue by operator (Rush Street alongside) | Too few quarters | DraftKings' own takings in New York, New Jersey and Massachusetts beat the hardest simple forecast in 10 of 11 quarters from 2024 (miss 5.1% against 17.9%), but 11 is one short of the bar and all were seen before freezing; held at caution until the February 2027 results. Rush Street: too little coverage (and 3 of 11). FanDuel: its US revenue cannot be scripted within Flutter's terms. See [studies/c_draftkings/results.md](studies/c_draftkings/results.md). |
| 39 | Embraer on its own quarterly commercial jet deliveries | Caution, close to worth building | Deliveries weighted by jet size, at last year's revenue per jet, beat 'same quarter a year ago' in 33 of 43 quarters outside 2020 to 2023 (miss 7.0% against 18.9%) and 28 of 35 before the last 8. Held below worth building: the last 8 are exactly 5 of 8 (3 of 6 unseen) and recent forecasts run low. Figures read through Quartr; embraer.com forbids scripted downloads. See [studies/c_embraer/results.md](studies/c_embraer/results.md). |
| 40 | Fanuc on Japan's monthly machine tool orders (JMTBA) | Skip | Industry orders times last year's ratio of Fanuc's FA orders to them beat 'same as last quarter' in only 8 of 17 quarters outside 2020 to 2023 (miss 14.1% against 14.8%); Fanuc's share of the industry swings between 9% and 21%. See [studies/c_fanuc/results.md](studies/c_fanuc/results.md). |
| 41 | J.B. Hunt on weekly rail container counts (STB) | Skip | Containers loaded by BNSF, Norfolk Southern and CSX, times last year's loads per container, beat 'same quarter a year ago' in 10 of 18 quarters outside 2020 to 2023 (miss 4.1% against 3.8%), though 7 of the last 8. See [studies/c_jbhunt/results.md](studies/c_jbhunt/results.md). |
| 42 | Tokyo Electron on Japan's exports of chip-making machines (customs, e-Stat) | Skip | Tokyo Electron's own half-year and full-year forecasts beat the export forecast in all 9 quarters they cover; with them counted, 4 of 11 wins outside 2020 to 2023. Against the seasonal average alone, 8 of 11, but only 11 quarters since its 2021 accounting change. See [studies/c_tokyo_electron/results.md](studies/c_tokyo_electron/results.md). |
| 43 | American Airlines' fuel price per gallon on all-airline fuel data (BTS) and diesel | Caution | The industry's fuel price plus American's usual gap beat the benchmark (the company's own guidance where given, else last quarter's price) in 12 of 18 quarters outside 2020 to 2023 (miss 1.9% against 2.6%). It adds almost nothing when American gives guidance; the gain comes from 2025, when none was found. One input was late in 5 quarters. See [studies/c_american_airlines/results.md](studies/c_american_airlines/results.md). |
| 44 | USS (Japanese used-car auctions) on its own monthly car counts | Caution, close to worth building | Cars entered and sold, at last quarter's fees, beat the hardest simple forecast in 25 of 31 quarters outside 2020 to 2023 (miss 0.9% against 2.8%), about a month before results. Its 2015 to 2019 quarters, never tried before, pass by themselves (16 of 20). Held lower because all of the last 8 had been seen; it misses fee rises for a quarter. See [studies/c_uss/results.md](studies/c_uss/results.md). |
| 45 | Genmab's Darzalex royalty on Johnson & Johnson's sales of the drug | Caution, close to worth building | One company's sales put through a contract give another's royalty: 20 of 23 quarters outside 2020 to 2023 (miss 1.9% against 10.7%), 14 to 29 days early. Held lower because six of the last 8 had been seen. It is arithmetic on public numbers. See [studies/c_genmab/results.md](studies/c_genmab/results.md). |
| 46 | Embraer's business-jet revenue on its own deliveries | Caution | Deliveries weighted by jet size beat the benchmark in 31 of 43 quarters outside 2020 to 2023 (72%, miss 11.9% against 27.0%), but one win fewer would fail. The search for release dates also corrected the timing in the commercial-jet test (row 39); no result changed there. See [studies/c_embraer_exec/results.md](studies/c_embraer_exec/results.md). |
| 47 | Atlas Honda (Pakistan motorcycles) on the industry's monthly count of its sales | Caution, close to worth building | Motorcycles sold, at last quarter's sales per motorcycle, beat the hardest simple forecast in 22 of 29 quarters outside 2020 to 2023 (miss 1.5% against 5.7%), usually 17 days before results. It meets every bar, but one with nothing to spare, so the protocol holds it at caution. It misses price rises for a quarter. See [studies/c_atlas_honda/results.md](studies/c_atlas_honda/results.md). |
| 48 | Labrador Iron Ore Royalty on one mine's tonnes, iron ore prices and the dollar | Caution | Three sources crossed beat "same as last quarter" in 13 of 14 quarters outside 2020 to 2023 (miss 8.6% against 16.5%). Held at caution because our scout had already seen all but 3 of those quarters. Two misses were 19% and 34%. See [studies/c_labrador/results.md](studies/c_labrador/results.md). |
| 49 | Game launches: do older games in a series sell more when a new one comes out? (CD Projekt, 11 bit, Paradox, Ubisoft, Krafton) | Not as a rule; no earlier verdict changes | Across 21 sequels the older games' Steam reviews typically moved -5% at launch, no better than random dates. Some jumped (Subnautica 2, Frostpunk 2), others were replaced (Crusader Kings III, Europa Universalis V). Weighting reviews by the age of the game did not pass as a sales forecast for any of four companies. TV shows and big expansions look stronger but are too few to judge. See [studies/f_launch_lift/results.md](studies/f_launch_lift/results.md). |
| 50 | China Shenhua and China Coal on their own monthly sales volumes | Caution for both; Shenhua close to worth building | Coal and electricity sold, at last year's prices, beat the hardest simple forecast for Shenhua in 33 of 47 quarters outside 2020 to 2023 (70.2%, miss 5.0% against 10.4%). That meets every bar by a single win, so it is held at caution. The same method, unchanged, won 22 of 38 for China Coal (miss 8.1% against 11.0%). See [studies/c_china_coal/results.md](studies/c_china_coal/results.md). |
| 51 | Suzuki on its monthly car counts and exchange rates | Caution | Usually close (miss 3.5% against 6.7%) but won only 15 of 26 quarters outside 2020 to 2023. A first score of 13 of 18 had left out eight early quarters; the reviewer found them. See [studies/c_suzuki/results.md](studies/c_suzuki/results.md). |
| 52 | Mexican airports (OMA, GAP, ASUR) on passengers and the peso | Too few quarters | Each has 11 usable quarters and needs 12. So far OMA won 8 (miss 2.3% against 4.5%), GAP 7 (4.3% against 7.0%) and ASUR 3 (6.5% against 5.3%). One re-score is due after the February 2027 results. See [studies/c_mexico_airports/results.md](studies/c_mexico_airports/results.md). |
| 53 | Great Wall Motor, China Southern Airlines and BYD on their own monthly notices | Caution for all three; Great Wall close to worth building | Vehicles sold (or traffic carried) moved on from the last known revenue. Outside 2020 to 2023 Great Wall won 27 of 36 quarters (miss 4.8% against 12.2%), China Southern 18 of 26 (2.7% against 6.9%) and BYD 11 of 18 (6.2% against 10.8%); each won 5 of the last 8. Great Wall meets every bar, but one fewer win would fail it. See [studies/c_hk_trio/results.md](studies/c_hk_trio/results.md). |
| 54 | Geely, China Eastern, Air China and Cathay Pacific on their own monthly notices | Geely: worth building; China Eastern and Air China: caution; Cathay: skip | Vehicles sold (or traffic carried) moved on from the last known revenue. Outside 2020 to 2023 Geely won 25 of 30 periods (miss 5.8% against 12.4%), though only 3 of the last 8 against a growth forecast; China Eastern 16 of 26 (3.4% against 7.4%) once the harder rival is used, 23 of 26 against the one first picked; Air China 17 of 26 (5.1% against 7.3%); Cathay 8 of 19. See [studies/c_hk_four/results.md](studies/c_hk_four/results.md). |
| 55 | TVS Motor, Dom Development and Hypoport on their own early volume notices | TVS and Dom: worth building; Hypoport: caution | Motorbikes sold, flats handed over or mortgages arranged, moved on from recent revenue. Outside 2020 to 2023 TVS won 25 of 31 quarters (miss 1.7% against 6.4%), Dom 28 of 31 (8.0% against 31.0%, though simple forecasts are very weak there) and Hypoport 19 of 33 (4.8% against 6.6%; no edge before 2020, nine of nine since 2024). See [studies/c_dom_tvs_hypoport/results.md](studies/c_dom_tvs_hypoport/results.md). |
| 56 | Hydro One (power demand), Cross-Harbour (driving tests) and Tan Chong Motor (car registrations) | Hydro One and Tan Chong Motor: caution; Cross-Harbour: skip | Public counts of each company's own activity. Outside 2020 to 2023 Hydro One won 14 of 23 quarters (miss 4.1% against 5.7%), Tan Chong 18 of 31 (6.5% against 10.0%, but 3 of the last 8) and Cross-Harbour 8 of 17 half-years (4.7% against 5.7%), one short of caution. See [Hydro One](studies/c_hydro_one/results.md), [Cross-Harbour](studies/c_cross_harbour/results.md), [Tan Chong Motor](studies/c_tan_chong_motor/results.md). |
| 57 | Chubu Suisan (fish sold in Nagoya's market), DH Group (loans arranged) and Pakistan State Oil (fuel tonnes x pump prices) | DH Group: caution; Chubu Suisan: skip; Pakistan State Oil: too few quarters | Counts of each company's own activity. Outside 2020 to 2023 DH Group won 11 of 19 quarters (miss 3.8% against 7.1%) and Chubu Suisan 14 of 28 (2.5% against 2.5%; its sales hardly move). Pakistan State Oil won all 9 quarters that could be forecast on time (0.9% against 12.3%), but 12 are needed; the reviewer removed four that used tonnes printed later. See [Chubu Suisan](studies/c_chubu_suisan/results.md), [DH Group](studies/c_dh_group/results.md), [Pakistan State Oil](studies/c_pso/results.md). |
| 58 | Kinross and Lundin Mining (one mine each, on its Brazilian town's exports) and Direcional (unbooked home sales plus early sales) | Skip for all three | The right count, in the wrong quarter. Outside 2020 to 2023 Kinross's Paracatu mine won 8 of 19 quarters (miss 5.8% against 10.3%), Lundin's Chapada mine 6 of 12 (22.4% against 13.0%) and Direcional 10 of 31 (13.1% against 11.5%). Exports are counted at a different time from the sale, and Direcional's share booked per quarter keeps moving. See [Kinross](studies/c_kinross_paracatu/results.md), [Lundin](studies/c_lundin_chapada/results.md), [Direcional](studies/c_direcional/results.md). |
| 59 | Vibra Energia (its own litres x prices), MRV (unbooked home sales x last quarter's share), Endeavour Silver (ounces sold x prices), Matsui Securities (its own monthly trading) | Vibra: too few quarters; MRV: caution; Endeavour and Matsui: not testable | Vibra won all 11 quarters that count (miss 0.97% against 5.68%), but 12 are needed, and for four of them only the regulator's timetable shows the data was out in time. MRV won 18 of 31 (6.1% against 7.6%), mostly thanks to two quarters. Endeavour was first written up as a pass (24 of 26) and withdrawn by the review: its early figures were not read in places we may use. Matsui's site needs permission. See [Vibra](studies/c_vibra/results.md), [MRV](studies/c_mrv/results.md), [Endeavour Silver](studies/c_endeavour_silver/results.md), [Matsui](studies/c_matsui/results.md). |
| 60 | Ipiranga (its own litres x prices), Guangzhou Automobile (own-brand cars sold), China Longyuan Power (its own power output) | Ipiranga: too few quarters; Guangzhou Automobile and China Longyuan: caution | Each company's own monthly count, moved on from recent revenue. Outside 2020 to 2023 Ipiranga won 9 of 11 (miss 1.7% against 2.7%), which supports the Vibra method but covers the same quarters. Guangzhou Automobile won 22 of 36 (9.6% against 12.2%) but 3 of the last 8. China Longyuan won 26 of 40 (7.4% against 9.1%), all thanks to 2012 to 2019: since 2024 its selling price has swung and the edge is gone. See [Ipiranga](studies/c_ipiranga/results.md), [Guangzhou Automobile](studies/c_gac/results.md), [China Longyuan](studies/c_longyuan/results.md). |
| 61 | COSCO SHIPPING Holdings (its subsidiary's early revenue), Chow Tai Fook (its own shop-sales growth), Humana (Medicare member counts), Renova (its own power sales) | COSCO: worth building; Chow Tai Fook and Humana: caution; Renova: not testable | Outside 2020 to 2023 COSCO won 21 of 28 quarters (miss 3.5% against 10.3%) and 6 of the last 8, with one win to spare. Chow Tai Fook won 12 of 16 half-years (1.5% against 11.7%) and Humana 13 of 18 quarters (1.5% against 2.1%); both sit exactly on the bar, and the reviewers lowered both to caution. For Humana, last quarter's premiums plus company guidance do better than the member counts. Renova's site needs permission. See [COSCO](studies/c_cosco/results.md), [Chow Tai Fook](studies/c_chow_tai_fook/results.md), [Humana](studies/c_humana/results.md), [Renova](studies/c_renova/results.md). |
| 62 | ENAV (Italy's billed air traffic x the published price), China Merchants Port (its own volumes by terminal), TravelSky (its own booking counts) | ENAV: too few quarters; China Merchants Port and TravelSky: caution | ENAV's forecast missed by only 0.39% (against 2.25%) and won 10 of the 11 quarters that count, but 12 are needed, and it forecasts the billed amount before a regulator's adjustment. China Merchants Port won 10 of 13 half-years with proven dates (3.1% against 7.3%), but has shown no edge since 2024, and its parent's quarterly reports are now the better guide. TravelSky won 19 of 22 half-years against "same as the last half" (2.3% against 5.5%) but only 13 against repeating the latest growth, and its monthly papers sit on a site that refuses scripts. See [ENAV](studies/c_enav/results.md), [China Merchants Port](studies/c_cmport/results.md), [TravelSky](studies/c_travelsky/results.md). |
| 63 | Weichai Power (KION's earlier report), Porsche SE (Volkswagen's earlier profit), Yamato (its own parcels), Getlink (its own trucks and cars), and ENAV again with older reports added | Weichai, Getlink and ENAV: caution; Porsche SE and Yamato: skip | Outside 2020 to 2023 Weichai won 11 of 15 half-years (miss 1.1% against 1.9%) and Getlink 17 of 23 quarters (1.6% against 2.9%), both with no win to spare. ENAV now has 23 quarters and won 20 (0.6% against 2.4%), but only 4 of the last 8 against its own guidance and remarks. Porsche SE is matched by a plain sum with the same report. Yamato won 19 of 33 (1.7% against 1.7%), so its parcel counts add nothing. See [Weichai](studies/c_weichai/results.md), [Porsche SE](studies/c_porsche_se/results.md), [Yamato](studies/c_yamato/results.md), [Getlink](studies/c_getlink/results.md), [ENAV](studies/c_enav/results.md). |
| 64 | Meridian Energy (its own monthly table), MTR (its passengers by service), Legend Holdings (Lenovo's earlier report), Avanza, Matsuda Sangyo and PrairieSky (own statistics or public prices) | Meridian: worth building; MTR: caution, only just; Legend: skip; the other three: not testable without permission | Outside 2020 to 2023 Meridian won 12 of 14 half-years (0.8% against 7.0%), but it is almost all bookkeeping. MTR won 12 of 20 (1.5% against 1.9%), and total passengers alone do nearly as well. Legend won 5 of 13 against a one-line sum with the same report. Avanza's site bans scripts; Matsuda's and PrairieSky's warn against copying. See [Meridian](studies/c_meridian/results.md), [MTR](studies/c_mtr/results.md), [Legend](studies/c_legend/results.md), [Avanza](studies/c_avanza/results.md), [Matsuda](studies/c_matsuda/results.md), [PrairieSky](studies/c_prairiesky/results.md). |
| 65 | Gross margins and one revenue line, first group: Luk Fook and Chow Sang Sang (age of the gold stock), Constellium (metal price lag), Evergreen Marine (known revenue), Vestas (old order prices), Insteel (steel rod), NVR (order backlog) | Luk Fook and Constellium: caution; the other five: skip | Outside 2020 to 2023 Luk Fook won 18 of 24 half-years (miss 1.2 against 1.5 points) but a plain gold rule with a learned delay does nearly as well, and the same rule won 3 of 24 at Chow Sang Sang. Constellium won 15 of 24 quarters (8.4m against 16.8m), all thanks to 2025 and 2026. Evergreen won 17 of 33, Vestas 11 of 35, Insteel 14 of 28 and NVR 9 of 19. See [Luk Fook and Chow Sang Sang](studies/c_luk_fook/results.md), [Constellium](studies/c_constellium/results.md), [Evergreen](studies/c_evergreen_marine/results.md), [Vestas](studies/c_vestas/results.md), [Insteel](studies/c_insteel/results.md), [NVR](studies/c_nvr/results.md). |
| 66 | Six European groups (known parts of revenue), CCU (Argentine accounting), Osaka Gas (billing delay) | European groups: caution, at its lowest edge; CCU and Osaka Gas: skip | Outside 2020 to 2023 the European groups won 91 of 161 company-quarters (2.6% against 3.0%), with nothing left once the simple forecast also counts working days. CCU won 6 of 16 (29.6% against 22.2%). Osaka Gas won 26 of 46 (3.3 against 3.5 billion yen): Japan's gas import prices give the direction, but a plain rule using them does nearly as well. See [European groups](studies/c_revenue_bridge/results.md), [CCU](studies/c_argentina_reset/results.md), [Osaka Gas](studies/c_japan_city_gas/results.md). |
| 67 | A pool of ten firms that hold old stock, Lenovo (memory prices), Expeditors (rivals' earlier reports), Japanese drug makers (state price cuts), Kimberly-Clark de Mexico (the peso) | Pool, Lenovo and Expeditors: skip; the other two: too few quarters, not scored | Outside 2020 to 2023 the pool won 86 of 228 (2.4 against 1.8 points) and lost at every firm. Lenovo won 6 of 54, because no link to memory prices was found. Expeditors won 13 of 31 (7.1% against 5.9%). Only 3 drug price cuts and 11 Kimberly-Clark quarters can be used, and 12 are needed. See [pool](studies/c_stock_clock/results.md), [Lenovo](studies/c_memory_buyers/results.md), [Expeditors](studies/c_expeditors/results.md), [drug makers](studies/c_drug_price_list/results.md), [Kimberly-Clark](studies/c_kimberly_clark_mexico/results.md). |
| 68 | Importing shops: Clas Ohlson, Kid and Europris (the old dollar rate) | Skip | Outside 2020 to 2023 the forecast of gross margin won 36 of 74 quarters (1.07 against 1.08 points). A margin of a year ago with a plain dollar change does as well. See [importing shops](studies/c_importers_clock/results.md). |
| Audit | Checkpoint audit of the tests of 17 and 18 December by six independent auditors | Orsted and TUI changed to not testable; Antofagasta to failed; Suburban numbers corrected | No use of future data and no misread company figure that changed a result. Four habits were written into the protocol as rules (caution versus skip; newest published figure as a simple forecast; not testable when the fixed signal cannot be built; calendar cut for 2020 to 2023). See [studies/CHECKPOINT_2026-12-18.md](studies/CHECKPOINT_2026-12-18.md). |

**Rule change, 21 November 2026.** A signal no longer has to beat the company's own guidance to count. Companies miss their guidance, and the gap between results and guidance is what moves the share price. Cameco and Robert Half, first recorded as "no lead" because the company's guidance forecast better, are now "caution". "No lead" is kept for companies that publish the actual figure first. Version 2 of the deep-test protocol also requires alternative data (satellite, ship and flight tracking, web and app data, store scrapers) in every test, and pools similar companies so the models have enough data.

**Screen of the untested ideas, 22 November 2026.** After six family tests, the 222 untested ideas were checked on paper against the causes of earlier failures (`studies/SCREEN.md`; results in `studies/screen/screen_results.csv`). Two owner's rules apply: part of a quarter's data before the release is enough, and a signal covering a segment of at least 15% of revenue is enough. Outcome: 4 ready to test, 55 testable with hand work, 28 to collect data for first, and 135 set aside, mostly because the signal is broad attention data (search interest, web rank) and not a count of the company's own activity, or because goods are counted weeks before the sale is booked. Set-aside ideas keep their score and stay "Not tested".

### One-at-a-time tests

Further ideas are tested one at a time, in the order of [studies/test_queue.csv](studies/test_queue.csv). Each result is reviewed before the next test starts, and is logged in [studies/TEST_LOG.md](studies/TEST_LOG.md) with what it taught.

| # | Company | Figure | Verdict | Key numbers |
|---|---|---|---|---|
| 1 | D.R. Horton | Net sales orders | Skip | Of six signal versions, only Redfin pending sales beat the simple forecast, narrowly (21 of 39 quarters). Resale and new-home orders moved in opposite directions in 14 of 48 quarters. |
| 2 | Landstar System | Truck revenue per load and loads | Skip | A truckload price index and Cass shipments track the figures but lose to the simple forecast without 2020-23. The lead is only 5 to 10 days, and Landstar gave quarter-to-date figures early in 11 of 47 quarters. |
| 3 | Melco Resorts | Macau operating revenue | Caution | Macau market revenue times last quarter's share won 24 of 32 quarters without 2020-23, but only 4 of 9 since Q3 2024; the edge came from the volatile 2014-16 market. |
| 4 | Murphy USA | Retail fuel margin per gallon | Caution | The pump-minus-wholesale price gap beat "same as last quarter" in 28 of 41 quarters, but "same as a year ago" only narrowly in calm years (14 of 22). |
| 5 | Okuma | Machine tool orders | Caution (first recorded as worth building) | Japan's industry orders, split into domestic and export and multiplied by Okuma's share of each, won 26 of 36 quarters against "same growth as last quarter". Against "same as last quarter", first scored in the review, it won 24 of 36 (67%) and 14 of 20 without 2020-23. The split version was chosen on the quarters it was scored on. Unverified: a trade newspaper may publish Okuma's own monthly orders, which would remove the lead. |
| 6 | Robert Half | Temporary staffing revenue | No lead | Robert Half's own guidance missed by 1.9 points on average, against 4.1 for the government's temp-help job count; each call also gives the next quarter's first weeks. |
| 7 | Sands China | Total net revenues | Caution (first recorded as worth building) | Macau market revenue times last quarter's share won 24 of 31 quarters without 2020-23 against the simple forecasts first tested. Against "same revenue as last quarter", first scored in the review, it won 18 of 31 and 4 of the last 8. The average miss is smaller on every cut (3.8 against 5.3 points); the win rate is not reliable. |
| 8 | Vale | Iron ore sales | Skip | Brazil's iron ore exports did not beat the simple forecasts, because Vale's sales drift from its exports by stock held in transit and in Asia (the ratio moves 11% a quarter). |
| 9 | ADP | US pays per control | Skip | Government payroll growth helped only in the 2020-23 swings; without those years it lost to "same as last quarter" (13 of 32), and ADP's own monthly employment report did no better. |
| 10 | Port of Tauranga | Container volumes and tonnes | Skip | Ship-tracking estimates barely move with box counts, because a quarter of boxes are transhipped, and the port's own October update already covers July to September. |
| 11 | Sigma Lithium | Lithium concentrate sold | Too few quarters | Brazil's customs exports won 9 of 12 quarters, but mostly by catching one shutdown quarter; in normal quarters it won 4 of 7. |

## Why ideas failed

The failures fell into seven patterns. Each shows something to check before trusting a free signal. The seventh is a fault in the tests, found by the review.

1. **The free data broke quietly.**
   - Dollar General's scraper sat frozen at 20,505 stores for over a year.
   - Wingstop's stopped picking up new restaurants in 2025.
   - TJX's added a whole region overnight, and Burlington's and Greggs' halved overnight.

   None of this shows in the scraper's own numbers; only comparing with the company's last reported figure reveals it. *Check:* every quarter, confirm that last quarter's signal matched what the company reported.
2. **The scope of the signal and the reported figure differed.**
   - Wendy's scraper includes US territories and, from 2026, international restaurants.
   - Abercrombie's includes franchise stores the company does not count.
   - Dine Brands switched to reporting totals including international.

   *Check:* compare the levels, not just the changes, before testing.
3. **There was too little change to forecast.** Cheesecake Factory, Natural Grocers, Portillo's and Warby Parker open about one to three locations a quarter, so a single store listed a week early decides the result. *Check:* the signal is only useful when the change is large relative to the noise.
4. **The company reports too fast, or the data comes too late.**
   - Dino Polska, Greggs, Domino's Pizza Group and Wetherspoon publish their own counts within days of the period end, so there is no lead to exploit.
   - Singapore's official hotel figures for a quarter's last month come out after Far East Hospitality Trust has already reported.

   *Check:* find the company's earliest disclosure, including trading updates, and the date each signal is actually published, before building anything.
5. **The signal only showed what was already public.**
   - Neste's shutdowns were all announced in advance.
   - Cameco's own price-sensitivity table already forecast its realised price better than the free prices did.

   *Check:* ask whether the signal tells you something the company has not already said.
6. **Crisis years carried the result, or the market link did not reach the company.**
   - In four of the six market studies, removing 2020 to 2023 (or the 2012 drought) made the link mostly disappear.
   - Galaxy, Avis, PBF and CF all looked strong across 2020 to 2023 and much weaker without it.
   - A market-level link also often weakens at company level. Galaxy's market share drifts, CF sells some tons at prices fixed months earlier, and Builders FirstSource's sales are moved by lumber prices and acquisitions as much as by housing starts.

   *Check:* always rerun without the crisis years, and test the company link separately from the market link.
7. **The test was set up too easily.** This is what the review found in 11 of 17 passes.
   - The simple forecast was easy to beat. Sands China and Okuma were never scored against "same as last quarter", and the store-count test used only "same openings as last quarter".
   - The store-count test dropped quarters where the scraped count disagreed with the reported one, using the figure it was trying to forecast.
   - Ross's press releases, McDonald's Japan's monthly counts and CEZ's daily plant bulletins were missed.

   *Check:* score against every simple forecast, including "same as last period" and "same period a year ago"; never drop a period using its own reported figure; search every channel for the company's own earlier disclosure; and have any pass reviewed independently before recording it.

## How the ranking works

`total` = lead + share + quarters testable + access + ease + test penalty.

| Test verdict | Penalty | Ideas |
|---|---|---|
| Passed | 0 | 9 |
| Caution | -1 | 106 |
| Too few quarters to judge | 0 | 24 |
| Not testable | 0 | 15 |
| Failed | -4 | 90 |
| Failed: no lead | -4 | 3 |
| Not tested | 0 | 182 |

The penalty is worked out automatically from the `test result` column (see `test_verdict` in `build/build_ideas.py`). Ties are broken by the share score, then by name. The top untested ideas outrank the passed ones because they score higher on the five measures. A pass confirms an idea works; it does not add points.

## What is in this repository

| Path | What it is |
|---|---|
| `ideas.csv` | All 370 ideas, ranked, with scores, flags, test verdict and test result |
| `studies/daily_sources/` | The combined list of 293 free sources that update daily (links, uses, terms, how to collect each), and the script that saves 17 of them |
| `rejected.csv` | Ideas set aside, with the reason and whether they came back |
| `pathways.md`, `pathways_batch2.md`, `pathways_batch3.md`, `pathways_batch4.md`, `pathways_rest.md` | Short build plans for the ideas |
| `market_studies.md` | The six market studies as designed |
| `studies/SUMMARY.md` | One-page summary of the first seven tests, with the review's corrections noted |
| `studies/REVIEW_OF_PASSES.md` | The independent review of every pass: before, after and the deciding reason |
| `studies/DEEP_TEST_PROTOCOL.md`, `studies/DEEP_TEST_LOG.md` | The deep-test method and a log of each deep test |
| `studies/f_<family>/` | Deep tests of families of similar companies |
| `studies/<test>/` | Scripts (`get_data.py`, `analyse.py`) and `results.md` for each market study and the store-count test |
| `studies/c_<company>/` | The ten company tests: scripts, `reported.csv` (reported figures with sources) and `results.md` |
| `studies/store_counts/data/reported_*.csv` | Reported store counts collected from company releases and filings, each with its source link |
| `studies/store_counts/data/summary.csv` | Per-chain results of the store-count test |
| `ASSUMPTIONS.md` | Choices made, terms questions and company events found along the way |
| `build/` | The scripts and idea data that generate `ideas.csv` and the pathways files |
| `open-signal-sources.csv` | The source list the ideas are built from |

## How to rerun

Requires Python 3.12 or later.

```
python -m venv .venv
.venv/Scripts/pip install pandas scipy xlrd openpyxl matplotlib   # on macOS or Linux: .venv/bin/pip
python build/build_ideas.py                # rebuilds ideas.csv
python build/merge_writeups.py             # rebuilds the pathways files
```

For the store-count test:

```
.venv/Scripts/python -I studies/store_counts/get_panel.py
.venv/Scripts/python -I studies/store_counts/series.py
.venv/Scripts/python -I studies/store_counts/analyse.py
```

Each market study has its own `get_data.py` and `analyse.py`. Downloaded data is not included in this repository (see below), so run `get_data.py` first.

## Data and terms

- **Downloaded third-party data is not committed.** That covers USDA, EIA, Eurostat, World Bank, FRED, IMF PortWatch and the raw All The Places statistics files. Each study's `get_data.py` fetches it again from the original source, so each provider's terms stay with that provider.
- **All The Places** data is public domain (CC0). The weekly series derived from it are included.
- **Reported store counts** are facts taken from company releases and filings, and each row links to its source.
- **Sites that blocked or discouraged automated access were not scripted** (Baker Hughes, the ifo institute, USDA NASS); free alternatives were used and are named in each `results.md`.

## Caveats

- **Spot-checked, not fully checked.** Reported counts and company facts were gathered by AI agents using web search. They were spot-checked, not checked value by value. Rows that could not be confirmed say "unverified".
- **Small samples.** The store-count results rest on 4 to 18 quarters per chain, and the three that pass rest on 13 to 17. That is suggestive, not proof.
- **Only the passes were reviewed.** The independent review covered the 17 results recorded as passes. Results recorded as caution or failed were not reviewed at that time; the tests of 26 December were, whatever their result.
- **Company figures for some tests came through a paid document service.** Volkswagen, Mowi, Rémy Cointreau, Samyang, BMW, Renault and APR had their own past reported figures read that way. Every signal is free.
- **Openings are not revenue.** A good openings forecast matters most for chains whose growth comes mainly from new stores.
- **Most ideas are untested.** 182 of the 429 ideas have not been tested. Several of the top-ranked untested ideas (Duolingo, Paradox Interactive, 11 bit studios, AMC) depend on Google Trends, Steam player counts or box-office sites, which a script cannot read freely without breaking their terms.
