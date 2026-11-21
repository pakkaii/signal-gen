# Assumptions and open points

Checked on 20 November 2026. Anything marked "unverified" in `ideas.csv` is listed here by type.

## Choices I made

- **Already-scoped ideas left out.** Logitech reviews and Chinese coal stack data are not in the list.
- **Scoring bands.** The 1 to 5 bands for each score are written at the top of `build/ideas_data.py`. Lead counts from the day the full-period signal is complete to the company's first disclosure.
- **Share score is marked down for market-wide signals.** Where a source measures a whole industry and not the company, the share score is one or two points lower than the company's revenue mix alone would give.
- **Cost and skill** are copied from the source CSV by the build script.
- **Tools & meta-lists** counts only where the tool is needed to collect the signal: Common Crawl (Klaviyo), data.gov.sg (CapitaLand Integrated Commercial Trust), changedetection.io (Nebius) and DuckDB (Venture Global).
- **How facts were checked.** Company facts came from web searches run by me and by five research agents. Some figures were read from search summaries or wire copies of a release, not the original filing. The links in each row are where to confirm them.

## Terms questions only you can settle

- **Is trading your own money "commercial use"?** Open-Meteo, OpenSky Network, ACLED and Arctic Shift (Reddit content) are free for non-commercial use only. Ideas using them: Suburban Propane, Vail Resorts, Six Flags, Sao Martinho, GrainCorp, Jet2, MMG, Reddit. Each has a substitute for weather (Copernicus Climate Data Store) but not for flight history or Reddit content.
- **Sources that forbid automated collection** are used by hand only: Box Office Mojo, The Numbers, camelcamelcamel, ImportYeti, PCPartPicker, Taiwan MOPS, Fiserv Small Business Index, Changi Airport statistics, DAT Trendlines.
- **Sources that restrict storing or republishing a series:** Drewry World Container Index, Freightos Baltic Index, DRAMeXchange, SMM metal prices. Keep a private log.

## Source-side facts not confirmed

- **All The Places archive depth.** I confirmed scrapers exist for Dutch Bros, Cava, Dino Polska and Action. I did not confirm how many past weekly builds can still be downloaded, so "quarters testable" is scored 2 for these four.
- **Release timing of several sources:** Comex Stat (Brazil), JMTBA orders, SEAJ billings, AEM monthly summary, Fiserv index, Singapore visitor arrivals, IDC shipment estimates, and USAspending posting delay for civilian agencies. Lead days for the ideas that use them assume the timing stated in each row.
- **PortWatch coverage.** Tauranga, Port Klang, Dampier, Port Walcott, Port Hedland, Newcastle, Gladstone, Tubarao, Itaqui, Sabine Pass, Corpus Christi and Plaquemines are in the port list. Calcasieu Pass (Venture Global) and Hay Point (Whitehaven) were not found or not checked.
- **Stale pages flagged in the CSV** that ideas still lean on: DRAMeXchange (Micron, Kioxia) and SMM metal prices (PLS).
- **Sigma Lithium export code.** The customs product code for its concentrate was not confirmed.

## Company facts not confirmed

- **Revenue or volume shares:** Cinemark (Latin America share), Verbund (hydro share, share of Austrian river plants), Suzano (pulp share of revenue), GEO Group (immigration detention share), Polestar (Europe share), Tesla (Europe plus China share), Equinor (Norwegian gas share and whether gas is reported separately), Nintendo (Japan share), Cirrus (US share), SQM (lithium share), Rio Tinto and Vale (iron ore share of earnings), Block, J.B. Hunt, Helmerich & Payne, Fraport, Orsted, Komatsu, GrainCorp, Mission Produce, Hims & Hers, MongoDB.
- **Listing dates,** which set how many quarters can be tested: Krafton, Duolingo, Hims & Hers, Toast, Klaviyo, EVgo, CoreWeave, Venture Global, Compass, Mission Produce, APR Corp, Cirrus, Kioxia.
- **Reporting practice:** whether Port of Tauranga's first-quarter trade update is regular; whether Fortescue's 8-day preliminary update is now regular; whether Vale still issues a stand-alone production report; whether Klaviyo gives a customer count every quarter; whether Oriental Land gives attendance quarterly; whether Nanjing Iron & Steel has one site; whether Formosa Petrochemical and Genting Singapore are single-asset companies; reporting lag for Helmerich & Payne, Maximus and Suburban Propane outside their year-end quarter.
- **Conflicting dates in sources:** SK hynix Q1 2026 (22 or 23 April), Dino Polska Q3 2026 (6 or 9 November), Sao Martinho (9 or 10 November).

## Events that change an idea

- **Sigma Lithium** was shut for most of Q3 2026 by a regulatory suspension and restarted in October.
- **Compass** closed its merger with Anywhere on 9 January 2026, which breaks its transaction history.
- **Mission Produce** bought Calavo on 28 May 2026, which lifts its volumes.
- **Polestar** is reported to be leaving the US market.
- **Jet2** plans to move from AIM to London's main market in December 2026.
- **Everyman Media** left AIM on 12 November 2026 and is in `rejected.csv`.
- **Cal-Maine Foods** now gets over half its sales from specialty eggs and prepared foods, which are not market-priced; its share score was cut for this.

## Why the list stops at 97

The pool ran to about 180 candidates. 81 failed a check and are in `rejected.csv`. The most common reasons were that the company already publishes the figure sooner, the source arrives after the company reports, or the terms forbid the collection the idea needs.

## Batch 2 (added 20 November 2026)

- **New rule.** Only ideas that need paid data, name an unlisted company or cannot be done with free data stay rejected. Weak exposure and short lead are now flags in `ideas.csv` (`exposure flag`, `lead flag`), derived from the share and lead scores.
- **What was added.** 45 ideas in autos and machinery (10), aviation (10), games, music, cinemas, parks and casinos (13), foot traffic (5) and travel (7). Nine came back from `rejected.csv`.
- **Rejected list.** Each row now has a status: 10 stay rejected, 9 were re-admitted, 62 are queued for later batches.
- **Ranks changed.** `pathways.md` still describes the batch 1 top 15. Galaxy Entertainment, 11 bit studios, AMC, Airbus and Far East Hospitality Trust now sit inside the overall top 10.
- **Still to add in later batches** (not yet checked): Ford, CarMax, Auto Trader, Renault, Ferrari, Vertu Motors, ChargePoint, Lyft, Safran, Kuehne+Nagel, Wheels Up, NetEase, Sega Sammy, Square Enix, Corsair, DraftKings, Netflix, HYBE, IMAX, Disney parks, Compagnie des Alpes, Melco, Douglas, Vicinity Centres, OUTFRONT Media, SBS Transit, Darden, Royal Caribbean, Melia, Avolta, CTS Eventim, plus the other queued rows in `rejected.csv`.

### Batch 2 facts not confirmed

- **Shares:** Subaru (US share), Hyundai (share exported from Korea), Volkswagen (Germany share), Hexcel (A350 share), Daimler Truck (revenue share of North America), Caterpillar (segment share), Fanuc (machine-tool share and the latest orders figure), Booking (Europe share), Whitbread (Premier Inn UK share), Nexon (Steam titles' share), CD Projekt and 11 bit studios (PC share), Take-Two (Grand Theft Auto VI's share of the launch quarter), Singapore Airlines (share of Changi traffic), Airbus and Boeing (commercial share of revenue).
- **Reporting practice:** easyJet's full-year results date; whether Volkswagen publishes monthly deliveries; exact posting day of Airbus's monthly file and Singapore Airlines' statistics; whether Southwest formally ended monthly traffic reports; AutoZone's other quarter-end dates; whether TUI has fully left the London exchange; Pearl Abyss's exchange.
- **Sources:** whether a Planet Fitness scraper exists in All The Places; the exact series in Singapore's monthly hotel table and its release day; history depth and licence of adsb.lol, which eight aviation ideas lean on.
- **Terms:** Chipotle relies on Google Maps popular times, which can only be read by hand under Google's terms. Pop Mart uses StockX by hand for the same reason.
- **Event:** Grand Theft Auto VI launched on consoles on 19 November 2026 according to launch-day coverage; logging for the Take-Two idea has to start now to capture the first weeks.

## Writeups for all ideas (added 20 November 2026)

- All 142 ideas now have a build pathway across `pathways.md` (15), `pathways_batch2.md` (14) and `pathways_rest.md` (113).
- The 113 in `pathways_rest.md` were drafted by four writing agents from the rows in `ideas.csv` only, then machine-checked: every section has the five parts, names each source exactly as in the CSV, is 95 to 200 words, and contains no figure that is not in its row. I read a sample by hand, not all 113.
- Thresholds in "What would prove it wrong" are method choices, not facts.
- `pathways_rest.md` opens with a list of ideas where the first test is thin and why.

## Batch 3 (added 20 November 2026)

- **What was added.** 85 ideas: the 31 companies named at the end of batch 2 and the 62 ideas that had been queued in `rejected.csv` (some overlap). `ideas.csv` now has 227 rows. `rejected.csv` keeps 10 rows that stay rejected; the other 71 are marked re-admitted.
- **How it was produced.** Seven research agents each checked their companies on the web, wrote the row and wrote the pathway. I checked every row by script (source names, scores, a link, flags matching the writeup) and reviewed the score table, but I did not re-check each company fact myself. Treat batch 3 facts as one step less checked than batch 1.
- **Weak by design.** 55 of the 85 are Weak on exposure and 21 have little or no lead. They are in the list because the new rule keeps them, not because they are good forecasts.
- **Ranks changed again.** Rank numbers in `pathways_rest.md` and `pathways_batch3.md` were refreshed to match `ideas.csv`. The numbers in `pathways.md` and `pathways_batch2.md` are still their original ones.

### Company events found in batch 3

- **SpaceX** is reported as listed on Nasdaq (SPCX) since 12 June 2026, so the satellite-count idea targets SpaceX and Starlink. It has only two quarterly reports as a listed company.
- **Corteva** spun out its seed business as **Vylor** (VYLR) on 1 October 2026; the crop-map idea is written for Vylor.
- **Nvidia** no longer reports Gaming on its own; it sits inside a new "Edge Computing" line, about 7% of revenue.
- **Alibaba** now reports its cloud business as "AI Cloud and Compute Services".
- **Netflix** gives no member count and no total viewing hours; revenue is the only figure left to forecast, and it guides that itself.
- **GoPro** has a pending merger with a closing deadline of 31 March 2027 and may stop trading when it closes.
- **Uniper** is 99.12% owned by the German state; a sale of the stake began in May 2026 and the outcome was not confirmed.
- **Melia** left Cuba in July 2026. **Wheels Up** is deliberately shrinking its fleet. **Disney** reports "global guests", not domestic attendance.
- **The Manheim used-car index is still published monthly**; only the page in the source list is stale.

### Batch 3 facts not confirmed

- Results for the September 2026 quarter were not yet findable for PDD and Alibaba (both due 19 November 2026) and MIXI; those rows use the previous period.
- Many revenue or volume shares are marked "unverified" in the rows (for example Ferrovial's US managed lanes, OUTFRONT's New York share, Traton's Europe share, Tesco's UK share, Hermes's exotic-skin share).
- Several figures came from trade press or wire copies because company pages blocked the reader: Becle, Hermes, ASML, Mowi, Remy Cointreau, Safran, Disney, Compagnie des Alpes, IMAX, Sega Sammy.
- Archive depth of All The Places (Wingstop, Shake Shack) is still unconfirmed, as in batch 1.

## Batch 4 (added 20 November 2026): the ideas you sent

- **What was added.** 72 company ideas built from your notes, plus `market_studies.md` for the six ideas that are market questions first (pests and prices, crop conditions and production, gas storage and prices, rig count and output, German truck mileage and industrial production, Baltic ship traffic and shortages). `ideas.csv` now has 299 rows.
- **How it was produced.** Same as batch 3: seven research agents checked companies on the web and wrote rows and pathways; I checked every row and section by script and reviewed the scores, but did not re-check each fact.
- **Rejected list.** The chip-stock idea was re-admitted because the Internet Archive is a free source of history. Nine ideas now stay rejected.
- **Pathway files.** `pathways_batch4.md` is grouped by your idea, not by rank. `build/merge_writeups.py` regenerates `pathways_rest.md`, `pathways_batch3.md` and `pathways_batch4.md` with current ranks after any rebuild.

### Where your ideas could not be delivered as written

- **Chagee and Mixue store tracking:** no All The Places scraper exists for either and open-map coverage of China is thin. Mixue reports its store count only twice a year.
- **CruiseMapper:** no download, and automated collection needs permission. It can flag idle ships and incidents by hand; it cannot estimate revenue.
- **European Industrial Emissions Portal:** yearly and about two years behind. It explains past utilisation; heat spots from space give only an on or off check.
- **Indeed job postings by company:** the open data is by sector, country and city only.
- **Pest detections:** too few dated events to backtest at company level; the test belongs in the market study.
- **Office attendance and caterers:** none of Compass, Aramark or Sodexo gives a number for office catering, and Sodexo's fell while attendance rose.
- **Eurocontrol by airline:** the files count flights by airport and arrive a month or more behind; a real lead needs your own daily flight recorder.
- **Rail traffic for Union Pacific and CSX:** both publish their own weekly carloads first.

### Company events found in batch 4

- **HHLA:** shareholders approved a squeeze-out on 11 June 2026; whether it has taken effect and the shares still trade is unverified.
- **Deoleo:** agreed on 5 November 2026 to sell about 92% of its operating business; the listing may not last.
- **thyssenkrupp:** spun off its materials trading arm (now tk accelis) on 28 October 2026.
- **Salzgitter:** consolidated a second steelworks from July 2026, which inflates its 2026 output growth.
- **Centrica:** its Rough gas storage site was reported empty in 2026 and may close.
- **FMC:** third-quarter 2026 revenue collapsed after a one-off commercial reset.
- **Carnival:** now trades only on the NYSE after unifying its dual listing in May 2026.
- **Sany Heavy** is also listed in Hong Kong, and most of its revenue is now overseas.
- **Leapmotor** began building cars in Spain in October 2026, so European sales will stop showing up as exports.

### Batch 4 facts not confirmed

- Some dates and names were written from an agent's memory, not checked on the web: the first-finding dates for banana and olive diseases, SLC Agricola's farm states, the Bunge and Viterra merger date, and Vita Coco's former legal name.
- Archive depth of All The Places, the lag of ImportYeti, the number of usable Internet Archive captures of Octopart, and the posting day of Komatsu's monthly data are all still unconfirmed.
- Several figures are from secondary sources or an earlier period where the latest release was not found (UPM deliveries, DHL parcel volumes, Compass and Hays shares).

## Tests on real data (20 November 2026)

- Six market studies and a store-count test were run; see `studies/SUMMARY.md`. Each idea they affect now has a line in the new `test result` column of `ideas.csv`; 51 rows are tested, the rest say "Not tested".
- **All The Places history is now confirmed:** 258 weekly runs with per-chain counts from 15 November 2021. The "archive depth unverified" note in earlier rows is resolved; scores for Dutch Bros, Five Below, Shake Shack, Wingstop, Dino Polska and 3i Group were updated.
- **Dino Polska's lead was cut to 1:** it publishes its store count 2 to 5 days after each quarter.
- **Nine tested store-count ideas were added as batch 5** (Burlington, Fastned, Sweetgreen, Portillo's, Chipotle, Academy Sports, Dollar General, Greggs, Murphy USA). Their build steps are in `studies/store_counts/results.md`, not in a pathways file. These companies now have two rows each, within the four-per-company limit.
- **Sources outside the CSV used by the tests:** company filings for reported store counts, the USDA APHIS bird flu list, FAO and Friedrich-Loeffler-Institut swine fever dates, USDA reports from the National Agricultural Library archive, Eurostat gas stocks, Neste's own reports, and keyless EIA history files. Each `results.md` lists them.
- **Robots and blocks respected:** Baker Hughes (403), the ifo site (bot check), USDA NASS (robots.txt disallows automated readers) and ENTSOG were not scripted.
- **Python environment:** `.venv` in the project folder holds pandas, scipy, xlrd, openpyxl and matplotlib for the study scripts.
- **Store-count round 2 (same day):** 42 more chains were tested against 738 reported counts collected from company releases and filings.
  - 35 new store-count rows were added (also batch 5), and three existing rows got a test result: Advance Auto Parts, Floor & Decor and J D Wetherspoon. 89 rows are now tested.
  - Round 2 verdicts follow one fixed rule, set out in `studies/store_counts/results.md` and coded in `build/test_results_round2.py`. Rerunning the test and the build updates them.
  - No rows were added for Sleep Number or Mister Car Wash. Web search confirmed that Sleep Number's assets were sold to Sleep Country Canada (closed 31 Jul 2026) and its shares delisted, and that Mister Car Wash was taken private by Leonard Green (19 May 2026).
  - Dine Brands now has two rows (Applebee's and IHOP), within the limit.
  - The five scores still ignore the test result, so failed store-count rows can rank high. Read the `test result` column first. (Superseded later the same day: a failed test now subtracts 4 from the total and a caution result subtracts 1.)
- **Company tests of ten top-ranked ideas (same day):** PBF Energy, CF Industries, Galaxy Entertainment, Far East Hospitality Trust, Avis, Builders FirstSource, Airbus, Cameco, EVgo and CEZ were tested against their own reported figures. The method is in `studies/COMPANY_TEST_BRIEF.md`, and the results are in `studies/c_<company>/results.md`.
  - Duolingo, Paradox Interactive, 11 bit studios and AMC were not tested. Their signals rely on Google Trends, Steam player sites or box-office sites, which cannot be read by script within their terms.
  - Reported figures come mainly from SEC EDGAR, HKEX filings and the companies' own results files, all outside the CSV and listed in each `reported.csv`.
  - **Redfin terms correction (D.R. Horton test):** `open-signal-sources.csv` describes the Redfin Data Center as free with attribution. Redfin's Terms of Use limit use to personal, non-commercial purposes and forbid redistribution and automated downloading without written permission. The test fetched each file once. Its `get_data.py` now asks for a manual download, and no Redfin data is in the repository.
  - Sites that refused scripts were not worked around: Airbus's yearly archive files, the SingStat API (data.gov.sg was used instead), the BLS bulk download site and Changi Airport. NREL's API now lives at `developer.nlr.gov` and was used with the public `DEMO_KEY`.
