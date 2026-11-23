# European airlines: source notes

Work done on 23 November 2026 in two sittings (the first was cut off by a server error; the second checked what was on disk, fetched only what was missing, and finished). Every request is in `requests_log.csv` with its time, status and the server's Last-Modified date.

## Signals

| Source | Address | Script allowed? | What it holds | When public | Used |
|---|---|---|---|---|---|
| **Eurocontrol "Daily Traffic Variation - Aircraft Operators"** | `https://www.eurocontrol.int/Economics/Download/Aircraft_Operators.xlsx` | Yes: robots file does not disallow `/Economics/`, no crawl delay; the notice inside the file allows copying "in whole or in part" with the copyright notice kept | Flights per day for 52 airline groups (flights under air traffic control). Each row also carries the matching weekday one year earlier and in 2019. Holds the current year only; overwritten every morning | **Next morning.** File written Mon 23 Nov 2026 07:25 GMT holds days to Sun 22 Nov. Two archived copies show the same (scout) | Main signal |
| Internet Archive copies of that file | `web.archive.org/web/<timestamp>id_/...Aircraft_Operators.xlsx`, copies of 1 May 2024, 14 Jan 2026, 15 Sep 2026 | No robots file on web.archive.org; the Archive's terms of use were not read (**unverified**) | History: 2 Oct 2022 to 2 May 2023, and 1 Oct 2023 onward | Not a live source | Backtest history |
| **Eurocontrol "Daily Traffic Variation - Airports"** | `https://www.eurocontrol.int/Economics/Download/Airports.xlsx` | Yes (same host and notice) | Departures plus arrivals per day at **59 airports**, same layout. Includes Frankfurt, Munich, Zurich, Vienna, Brussels, Stansted, Dublin, Gatwick, Geneva, Budapest, Bucharest, Athens, Copenhagen, Paris CDG and Orly, Madrid, Barcelona, Palma, Malaga. **Not** in it: Bergamo, Charleroi, Luton, Basel | **Next morning** (same write time). Its 2025 and 2026 days are identical to the monthly airport file on all 7,560 airport-days compared | Check only |
| Eurocontrol monthly airport files | already on disk in `studies/f_airports/data/eurocontrol` (read only, nothing downloaded again) | Yes (airports test); terms: copy with credit, not for commercial purposes | Daily flights per airport from 2016 | About 16 days after month end | Airport stand-in signal |

Checks on the operator file (`vintage_check.csv`, `restatement_by_group.csv`):

- The May 2024 and January 2026 copies agree on every overlapping day.
- Today's file differs from the January 2026 copy for 2025 only at **TUI Group (-34%), AEGEAN Group (-4.5%) and DHL Group**. The groups used here (Ryanair, Wizz Air, easyJet, Lufthansa Airlines, SWISS, Austrian, Brussels Airlines, Eurowings) are identical in both. So for these airlines the counts are close to "as first published", but strictly they are **as last published in each copy**.
- Every growth rate is computed inside one file copy (its current-year column against its own previous-year column).
- History gap: May to September 2023 is in no copy, so year-on-year growth cannot be computed for May to September 2024.
- Which airlines sit inside each Eurocontrol "group" is on a lookup page that loads by script and was not read (**unverified**).

Not used, and why: Eurocontrol flight list (Parquet files; no Parquet reader in the environment and nothing may be installed); weekly Aviation Overview PDFs (numbers are in charts); ansperformance.eu portal, OpenSky, adsb.lol archive, Flightradar24, FlightAware, ADS-B Exchange (rules).

## Reported figures

| Company | Where | Script allowed? | What was read |
|---|---|---|---|
| **Ryanair** | `investor.ryanair.com/traffic/` (one page) and the public post list of `corporate.ryanair.com` for release dates | Robots: only `/wp-admin/` disallowed | Monthly guests April 2011 to October 2026 (187 months); 106 dated releases |
| **Wizz Air** | Investegate's copy of the stock-exchange notices, `www.investegate.co.uk/company/WIZZ` and one page per monthly notice | Robots file allows `/company/` and `/announcement/`. Terms of use (read in full): the site is "for Private Investors only" (access "in a personal capacity"), one may "download extracts ... for your personal reference", no commercial use, no redistribution of third-party content. Nothing about automated reading. **Owner to confirm this fits; the pages are for personal reference only and must not be republished.** wizzair.com itself answers scripts with a bot check and was not requested | 49 monthly notices, October 2022 to October 2026: seats and booked passengers, each with the year-ago month and the date |
| **easyJet** | PDFs on `s203.q4cdn.com` (no robots file); link list found by web search (`easyjet_links.csv`) because the company's own list needs a keyed feed | No robots file | 15 statements, 2023 to July 2026. Quarterly seats and passengers and the month-by-month table. Figures typed by hand in the first sitting (`easyjet_reported.csv`), each checked against the PDF's digits by `build_panel.py`; three months (July to September 2024) re-read by script in the second sitting (`easyjet_extract.py`) and agree |
| **Lufthansa** | Results press releases and two-page key-figures PDFs on `newsroom.lufthansagroup.com` (robots: all agents allowed, crawl delay 5 s; found through the site's sitemap) | Yes | Quarterly flights and passengers **2024 Q1 to 2026 Q3 only (11 quarters)**. 2024 quarters come from the previous-year columns of the 2025 documents |
| Lufthansa, earlier years | `investor-relations.lufthansagroup.com` (interim reports, and a "traffic figures" page) | **Not requested.** Its robots file allows generic agents but names ClaudeBot, anthropic-ai and Claude-Web as disallowed. That puts reading by this agent in question; the owner should rule or download the reports by hand | Nothing. This is why the 40-quarter backtest against hub airports could not be run |

Tried for pooled evidence and dropped: Finnair (traffic page is filled in by script, no figures in the HTML); Norwegian (HTTP 403 to the script: stopped); Turkish Airlines (HTTP 503 on the robots file: stopped); Pegasus (connection timed out: stopped); Icelandair (robots file read only). Air France-KLM, IAG, Jet2, TUI, SAS, Aegean: not requested (quarterly or half-yearly, fewer than 12 periods inside the signal's history).

## Requests (both sittings, from `requests_log.csv`)

One process per host with a lock file, at least 7 seconds between requests to a host (smallest gap logged: 7 s), User-Agent `research-script/1.0`, no cookies, nothing personal.

| Host | First sitting | Second sitting | Errors |
|---|---|---|---|
| www.eurocontrol.int | 2 | 0 | |
| web.archive.org | 3 | 0 | |
| newsroom.lufthansagroup.com | 71 | 0 | |
| s203.q4cdn.com | 13 | 2 | |
| investor.ryanair.com | 1 | 0 | |
| corporate.ryanair.com | 13 | 0 | |
| www.investegate.co.uk | 2 | 61 | two 404 (guessed addresses of the terms page) |
| investors.finnair.com | 2 | 0 | |
| www.norwegian.com | 3 | 0 | one 403 |
| investor.turkishairlines.com | 1 | 0 | one 503 |
| www.pegasusinvestorrelations.com | 1 | 0 | one timeout |
| www.icelandairgroup.com | 1 | 0 | |
| **Total** | **113 (25.2 MB)** | **63 (7.9 MB)** | |

Plus 4 web searches in the second sitting (to find two easyJet PDF addresses and the date of easyJet's next results). The scout's own requests before the test are listed in its report and are not in this log.
