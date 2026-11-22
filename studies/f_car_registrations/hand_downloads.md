# Hand downloads for the car-registrations test

What a script could not get on 22 November 2026, in order of how much each would unlock. Put typed figures in a CSV in this folder (not in `data/`) with columns `period_end,reported_value,release_date,source_url,note`, one source link per row.

## 1. BMW Group: battery-electric deliveries by quarter (unlocks BMW)

- **Site:** BMW Group newsroom, https://newsroom.bmwgroup.com/global/ (search "sales" and pick the quarterly sales releases, published about 13 days after each quarter), or the Investor Relations quarterly statements at https://www.bmwgroup.com/en/investor-relations.html.
- **What to type:** for each quarter from Q1 2020: BMW Group fully-electric (BEV) deliveries worldwide, the Europe figure where given, total deliveries, and the release date. About 27 quarters.
- **File name:** `bmw_reported.csv`. **How often:** once, then one row a quarter.
- **Why:** the German battery-electric registrations of BMW and MINI are already downloaded (24,084 in Q3 2026, 22% of BMW's worldwide battery-electric deliveries) and are public a week before BMW reports.

## 2. Volkswagen Group: missing quarters of Western Europe deliveries (lengthens VW's test)

- **Site:** https://www.volkswagen-group.com/en/publications (filter "Deliveries"), the monthly PDFs "Volkswagen Group deliveries to customers" for 2020 to 2023, and the quarterly deliveries press releases.
- **What to type:** Western Europe deliveries for Q1 and Q2 2019, every quarter of 2020, 2021 and 2022 except the fourth, and Q1 2026, with release dates. 13 quarters.
- **File name:** `vw_reported_extra.csv`. **How often:** once.

## 3. Renault Group: quarterly sales (unlocks Renault)

- **Site:** https://www.renaultgroup.com/en/finance/key-figures/monthly-sales/ (the list of monthly sales spreadsheets loads only in a browser) and the quarterly revenue press releases under Investors, Financial information.
- **What to download:** the monthly sales spreadsheets from 2019, noting **the date each was posted**. If Renault posts a month's worldwide sales before the Europe-wide table for that month (about the 22nd), the idea is "no lead".
- **What to type:** worldwide and Europe sales by quarter from 2019 with release dates. **File name:** `renault_reported.csv`.

## 4. Netherlands: RDW open data (adds a daily count for every company; Polestar needs it)

- **Nothing to do by hand.** The portal (https://opendata.rdw.nl) was down on the day of the test. Rerun `get_data.py rdw` when it is back; the query asks the server for counts by make and month, not the whole file.
- **Check to make then:** compare the monthly totals with the Dutch industry figures (BOVAG and RAI Vereniging monthly press release, https://www.raivereniging.nl) to see how many cars later exported or scrapped have dropped out.

## 5. Polestar: earlier quarters and more countries

- **Reported side:** SEC filings, https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=1884082&type=6-K . Type retail sales (the restated definition) for Q1 2022 to Q3 2024 into `polestar_reported.csv`. 11 quarters.
- **Signal side:** Sweden (Mobility Sweden, https://mobilitysweden.se, Statistik, Nyregistreringar, monthly spreadsheet by make), Norway (https://ofv.no/registreringsstatistikk, monthly by make) and the UK are Polestar's larger markets; monthly, about 2 working days after month end.

## 6. NIO: weekly insurance registrations in China (unlocks NIO)

- **Site:** https://cnevpost.com, search "insurance registrations" (one article a week, usually Tuesday, covering the week to Sunday).
- **What to type:** for each week from 2023: week start, week end, NIO-group registrations (NIO, Onvo and Firefly separately where given), article date and link. About 200 weeks; or start now and backfill a year.
- **File name:** `nio_weekly.csv`. **How often:** weekly.
- **Why:** NIO reports the month on the 1st. Three full weeks are out by about the 24th, a week before. NIO's own monthly figures can be read by script from its SEC 6-K filings.

## 7. Optional cross-checks

- **EU-EVs** (https://eu-evs.com): its robots file bars scripts from the brand and model pages. Read by hand for Tesla, Polestar and BMW in the daily countries, and check against KBA.
- **ACEA before June 2020:** older posts on https://www.acea.auto link to the wrong month's PDF. The press-release archive would have to be clicked through by hand (about 60 files for 2015 to 2019).
