# Avanza Bank: quarterly income from its own monthly statistics (25 December 2026)

**Verdict: not testable.** Avanza's terms forbid scripts, and no permitted copy of its monthly statistics was found. No statistics file was downloaded in this test, no income figure was collected and nothing was scored.

**Question.** Avanza is a Swedish online broker and bank. It prints trades, savings capital, loans and deposits every month, about 13 days before its quarterly results. Do they give quarterly operating income early?

**Not answered.** This is a problem of permission, not of history or timing.

## What stopped it

| Source | What its rules say | Result |
|---|---|---|
| **Avanza's sites** (the main signal) | Robots file: allowed. Terms, under "Användande av sajten och olovligt förfogande": "otillåtet att använda alla former av robotar, spindlar, scrapers och andra automatiska verktyg" | **Barred.** In English: all robots, spiders, scrapers and other automatic tools are forbidden. Only large search engines are exempt. |
| **mfn.se** (press release service) | Robots file: allowed for company pages. Clause 7.2 of the owner's [terms of service](https://terms.modularfinance.com/docs/terms-of-service) lets users copy only with the service's own export tools. The terms name MFN and claim to bind anyone who uses it, but define "you" as a paying customer. mfn.se itself does not link to them. | **In question.** Stopped; needs a ruling or permission. |
| **Nasdaq's news service** | nasdaq.com refused its robots file (403), and so did the attachment server | **Refused.** Not tried again. |
| **Quartr** | Holds 43 quarterly reports, January 2016 to September 2026, but no monthly notices | Fine for the income figures, not for this signal |
| inderes, globenewswire | Barred by the project | Not requested |

- **Which page the ban covers.** Avanza's [terms](https://www.avanza.se/sakerhet-villkor/anvandarvillkor.html) speak of its "hemsida" (website). The investor site links to them at the foot of its pages as its own terms, so we read them as covering it.
- **The owner's private-use ruling does not help.** It covers limits to personal use, not a ban on scripts.
- **Reports are not a substitute.** Avanza's quarterly reports may repeat the monthly counts, but they come out with the income figure. They would not show what was in print beforehand.

## What would open it

1. **Avanza's permission** (investor relations): scripted download, for private research, of the monthly statistics files from 2015 on. This is the best route, because it covers the whole history and the dates.
2. **Modular Finance's permission** for Avanza's notices on mfn.se. How far back they go was not checked. The one page tried showed no notices.
3. **By hand:** the terms bar automatic tools, not reading. The owner could note the figures from the quarter-end notices. The 23 quarters below need 69 monthly notices, or about 93 with 2016 and 2023 for the year-ago comparisons. Whether that is acceptable is the owner's call.

## If it opens

- **History is long enough.** Income reports reach back to early 2016. That allows about 23 countable quarters: 2017 to 2019 and January 2024 to September 2026.
- **Lines.** The scout's check found no commission turnover and no foreign turnover in the March 2015 file. A formula for the whole history must use trades, savings capital, loans and deposits. We did not check this ourselves.
- **A simple form to consider** (not frozen, nothing compared): last quarter's non-interest income moved by trades, plus last quarter's net interest moved by balances and the policy rate.
- **Hardest rivals to name:** last quarter; last quarter x change in trades; year ago; year ago x latest growth; year ago x growth in savings capital. Avanza's investor site also has a page of analysts' consensus forecasts. That page was not opened.
- **The Riksbank's terms** still have to be read. Its robots file allows its rate pages. We found no terms page and took no rates.

**Next results:** 22 January 2027 for October to December 2026 (Quartr's calendar). No live forecast was set up.

## Record

- **Versions tried:** none. No `frozen_choices.json` or scorer was written, because the test stopped before that step.
- **Seen beforehand:** income of SEK 1,334m for April to June 2026 (the scout's note), and from search summaries and Avanza's front page some customer, inflow and turnover figures for September and November 2026.
- **Requests:** all are in `requests_log.csv`. The terms page is an empty shell that fills itself by script, so its text was found through the site's own page system. That took 16 scripted requests to Avanza's sites, all made before the ban had been read. None was made after it. One web search for copies of the notices elsewhere was made after it. Its summary showed September 2026 figures, which were not used.
- **Earlier requests:** the idea scouts opened two of Avanza's statistics files by script on 23 December 2026, with the terms unread.
- **Nordnet,** the sister company in the idea list, appears to have its own page of rules on scraping (seen only as a search result, not opened). Read it before any test there.
