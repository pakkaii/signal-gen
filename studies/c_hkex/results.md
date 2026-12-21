# Hong Kong Exchanges and Clearing (HKEX): quarterly core revenue from its own turnover (21 December 2026)

**Short answer: not testable by script.**

HKEX's website terms of use forbid what the test needs. Read on 21 December 2026 at https://www.hkex.com.hk/Global/Exchange/Terms-of-Use, without HKEX's express written permission they do not allow:
- any robot, bot, spider, scraper or other automated tool used to access, obtain, copy or monitor any part of the website or its information;
- any "programmatic, scripted or other mechanical means" of access;
- any text or data mining or web scraping, for any purpose.

Personal viewing and saving of single pages is allowed; collections and databases built from the information are not.

The idea needed three things from HKEX's site:
- its daily cash-market turnover files (the statistics archive JSON);
- its Monthly Market Highlights (Stock Connect turnover);
- its quarterly results PDFs (core revenue and the fee lines).

All three are on HKEX's website, so neither the signal nor the company figure can be collected by script within these terms. The HKMA's HIBOR data was not reached; it would not be enough on its own.

**What was asked.** This study made three requests to www.hkex.com.hk: robots.txt (it allows everything but two listing-rule folders), the home page (to find the terms link), and the terms page. No data file was downloaded. The idea scout had earlier opened the 2025-2029 turnover file, the market highlights page and the Q3 2026 results PDF (studies/idea_scout/requests_log.csv), before the terms were read.

**What the idea was.** Core revenue = last quarter's cash trading and clearing fees × the change in cash turnover, plus Stock Connect fees × the change in Connect turnover, plus margin-fund investment income × the change in 3-month HIBOR, plus other lines from a year earlier. The scout's own check had already found it fragile: in Q3 2026 core revenue was flat while turnover fell 11%.

**Related.**
- HKEXnews (www.hkexnews.hk), HKEX's filings site, is run by HKEX too.
  - Whether its terms match the main site's is unverified; no further request was made to check.
  - Two earlier studies downloaded company filings from it by script (studies/c_galaxy and studies/f_macau, November 2026). This is raised with the owner.
- Other free sources of HKEX's daily turnover or its results were not looked for.
