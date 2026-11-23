# US airlines: source notes

Checked on 23 November 2026, in two sittings (an earlier run was cut off by a server error part-way through the downloads; this run finished them from what was on disk). Every request is in `data/requests.log`; counts are at the end.

## Signal sources

| Source | By airline? | Script allowed? | When public | Used? |
|---|---|---|---|---|
| **BTS on-time performance, reporting-carrier monthly files** (`https://transtats.bts.gov/PREZIP/`, one row per scheduled domestic flight) | Yes: the airline that operated the flight. Domestic flights only, no seats | Yes. A plain directory listing with direct zip links: no form, no session, no key. The host has no robots file (the address returns the site's "not found" page) and no terms page was found | **Once a month, whole months only, 30 to 104 days after the month ends (median 57 over 92 dated months, January 2019 to September 2026).** By year: median 46 days in 2019, 50 in 2020, 55 in 2021, 58 in 2022, 62 in 2023, 72 in 2024, 75 in 2025, 52 in 2026. Newest: September 2026 posted 19 November 2026 | **Yes: the signal.** 105 files, January 2018 to September 2026, 2.94 GB |
| **BTS on-time, marketing-carrier files** (same folder, January 2018 on) | Yes, by the brand that sold the ticket, with the operating airline in each row (so regional partners can be added to their parent) | Same folder, same access | Posted in the same minute as the reporting-carrier file every month of 2026 | Not downloaded (a second 3 GB). The next step for American's total departures and Alaska |
| **BTS T-100 segment data** (departures performed, seats, passengers by airline and month, international included) | Yes | **In question.** There is no file link: the download is a web form posted back with the page's hidden state fields. No T-100 file appears in the PREZIP folder. The form was not submitted | Later than the on-time file: the page read "Latest Available Data: August 2026" on 23 November 2026, when on-time already had September. Exact lag per month: unverified | No |
| **www.bts.gov** (release schedule, press notices) | n/a | **No.** Even its robots file answered 403, "Access Denied ... You don't have permission to access" (scout's request). Nothing else requested | n/a | No |
| **TSA daily passenger screenings** | No: one national total a day | **No.** The robots file answered 403 "Access Denied" (scout's request). No data request made | Next weekday (from the source list; not measured) | No: a national total is a proxy, and the site refuses scripts |
| **FAA OPSNET** (take-offs and landings at towers and control centres) | **No.** FAA's own definitions page splits operations by class of user only: "Air Carrier", "Air Taxi", "General Aviation", "Military" | Help page readable. The OPSNET query page answered 302 (a redirect the script did not complete) and the ASPM overview page answered 403, so no further request was made to aspm.faa.gov | unverified | No |
| **FAA ASPM** (by-airline delay tables) | By airline, but behind a log-in (from general knowledge: unverified, the overview page refused the script) | No | unverified | No |
| **adsb.lol daily archive** (aircraft tracks; the airline is read from the callsign, such as SWA) | Indirectly | Yes, keyless, open licence (ODbL 1.0). **Not downloaded: about 3.3 GB a day** (only the release index and licence were read, by the scout) | The next day (22 November 2026 was posted 23 November 03:28 UTC) | No. The only free, keyless daily count by airline found; it starts in March 2023 (from the airports study, not re-checked). Candidate for a collector |
| **Any other free daily count by airline with history** | | | | **None exists that was found.** OpenSky history needs an account; Flightradar24, FlightAware and ADS-B Exchange are not allowed; FAA by-airline tables need a log-in; schedule data (planned flights and seats) is a paid product |

### How the on-time publication dates were measured

- The date stamp the folder listing shows for each monthly zip (`ontime_release_dates.csv`; listing saved as `data/bts/prezip_index_20261123.html`).
- Checks: for September 2026 the stamp (19 November 2026) matches the date inside the zip and the server's Last-Modified date. In every month of 2026 the marketing-carrier file carries the same stamp to the minute. August and September 2025 share one stamp (12 December 2025), which would fit the US government shutdown of autumn 2025 (my reading, not confirmed from a BTS notice).
- Limits: a stamp is the date the file was last written, so it is strictly "no later than"; a file replaced by a corrected version would show the later date. The 2018 files (all stamped 13 April 2023) and December 2019 (6 December 2022) were plainly re-written later; for those months the analysis assumes the median lag of 2019 to 2021 (52 days) and marks them as assumed. Only December 2019 matters (it is the third month of a quarter, never public before a release).
- **The counts are as last published.** BTS can revise a month after first posting it; nobody kept the first versions, so the backtest uses today's files. How large revisions are is unverified.

### What the on-time file counts

- One row per scheduled domestic flight of a "reporting carrier" (an airline with at least 0.5% of domestic passenger revenue). Fields read: date, airline, cancelled flag, diverted flag, distance, origin and destination. Flown flights = flights minus cancelled (a diverted flight still counts as flown).
- Not in the file: international flights (Southwest's own trips run 2.5% to 3% above the count, American's mainline departures 18% to 25% above, JetBlue's 23% to 41% above, SkyWest's 1% to 5%, Frontier's 4% to 12%; Alaska's group figure 60% to 88% above the Alaska-coded count, because its regional partners fly under other codes), charter and ferry flights, and airlines below the threshold. In September 2026 twelve airlines report; Spirit, Hawaiian and Sun Country are not among them.
- Southwest's own monthly trips flown (printed in its 2018 traffic reports) against the count for the same month: the count is 2.5% to 3.3% lower in all four months available (`luv_monthly_check_2018.csv`).

## The companies' own figures

- **SEC EDGAR** (`https://data.sec.gov/submissions/` for the filing lists, `https://www.sec.gov/Archives/edgar/data/...` for the documents). Read with the same plain User-Agent the other studies in this repository use ("study-script/1.0 (python urllib)"), no personal detail, 6.5 seconds apart.
- **Structured data (XBRL) holds no operating statistics:** Southwest's company-facts file (639 accounting concepts, read by the scout) contains no trips, departures or seat miles. So each figure was read from the table in the results release (exhibit 99.1 of the 8-K with item 2.02), by a small shared parser (`relparse.py`).
- Read by script: Southwest (trips flown), American (mainline departures, thousands), SkyWest, JetBlue, Frontier (departures), Alaska Air Group (departures, thousands, only printed since the fourth quarter of 2022). The figure for a quarter is taken from the earliest document that printed it; the year-ago comparatives of every release were checked against the figure first published (`release_checks.csv`).
- **Earlier disclosure by the company itself** (filings between the quarter's end and the results release were listed for all six; four were opened):
  - **Southwest until January 2019:** a monthly traffic report, filed 5 to 10 days after each quarter, printed the quarter's trips flown itself. No lead in those years. The last was filed on 8 January 2019; none since.
  - **JetBlue until early 2020:** a monthly traffic report about 11 days after every month printed that month's departures (March 2019 report read; the others are listed under the same filing name and were not opened). Its 2019 quarters are left out of the test.
  - **American:** its investor updates filed about 12 days after the quarter (2019 to 2022) give approximate seat miles, not departures (April 2019 update read).
  - **Alaska:** its 2019 monthly traffic reports give passengers and seat miles, not departures.
  - **Guidance:** Southwest, American, Alaska, JetBlue and Frontier all guide next quarter's capacity (seat miles, not flights) in each results release, and an airline's schedule is on sale months ahead. Southwest's guidance was typed into `guidance.csv` (`make_guidance.py`), one source per row.
- **Not read:** Allegiant and Spirit (request cap; their filing lists only). Delta, United and Hawaiian print no flights figure (scout). Sun Country is not in the on-time file. Allegiant's monthly traffic page is filled in by a script from a vendor feed with an embedded key, so it was not called (scout).

## Requests

Both sittings together, from `data/requests.log` (557 lines). All GET, one downloader per host under a lock file, at least 6.5 seconds apart per host.

| Host | First sitting | Second sitting | Total | Codes |
|---|---|---|---|---|
| transtats.bts.gov | 15 (the folder listing and 14 monthly files) | 90 monthly files | 105 | all 200; 2.91 GB |
| www.sec.gov | 165 | 284 | 449 | 438 x 200, **11 x 403** |
| aspm.faa.gov | 3 | 0 | 3 | 200, 302, 403 |
| data.sec.gov | 0 | 0 | 0 | the eight filing lists and the September 2026 on-time file were copied from the scout's downloads |

- **The 11 refusals (first sitting):** the first attempt asked www.sec.gov for each filing's single-file text version (`<accession>.txt`); all 11 were answered 403. The run stopped and switched to the way the other studies read filings (the filing's `index.json`, then the exhibit), which was accepted every time. No retry loop.
- **www.sec.gov ended at 449 requests, over the "about 400" guide.** Reading a release takes two requests (index, then exhibit). To hold the number down, Frontier was read from its February 2022 release on, and Allegiant and Spirit were not read at all. Eight of the requests were four spot-check filings for the pre-announcement check; two re-read Southwest's July 2024 filing, where the first pick was the wrong exhibit (a press release about seating plans, not the results).
- **aspm.faa.gov:** one help page read (200); the OPSNET query page returned a redirect (302) and the ASPM overview page 403. Nothing further was requested from that host.
- **A stale lock** from the interrupted first sitting was removed after the process list showed no downloader running. The half-written March 2019 file was fetched again; nothing else was downloaded twice.
- **Not requested at all in this study:** www.bts.gov, www.tsa.gov, the T-100 form, adsb.lol, OpenSky, Flightradar24, FlightAware, ADS-B Exchange, ansperformance.eu, the Allegiant investor site. (The scout's own stage 0 requests, 55 in all, are listed in its report and are not in this log.)
- Dropped to stay within the download guide: on-time files before January 2018 (so the test starts at the first quarter of 2019), the marketing-carrier files, and the releases of Allegiant and Spirit.

