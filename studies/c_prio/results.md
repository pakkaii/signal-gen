# PRIO (Brazil, oil): quarterly revenue from its own monthly count of barrels sold

*Draft, not yet independently reviewed. 28 December 2026.*

## Verdict

**Not tested yet: access.** PRIO's monthly operating notes are not kept on PRIO's own site. Its pages only point to files on another company's hosts (mziq.com). The instructions for this test treat those hosts as closed, and the owner's ruling covers PRIO's own site only. So the test stopped before any note was opened. Nothing was scored, and this says nothing about whether the idea works.

## What was found

- **Rules for robots at ri.prio3.com.br:** read first. Ordinary pages are allowed. The folder where a site of this kind keeps its own uploads is barred, except for pictures.
- **Pages opened:** four addresses in all, 10 seconds or more apart, none refused: the robots file, the older notices page, the download page and the results page. The notices page and home page saved earlier the same day by the idea finder were read from disk.
- **Where the files are:** the notices, download and results pages hold no document links at all. A script fills the lists. On the home page, every document link goes to `api.mziq.com` or `filemanager-cdn.mziq.com`. No operating note was found on PRIO's own host.

## A point to check: which mziq.com host refused us

The project's own request logs for 28 December show one refusal (403) from mziq.com:

| Host | What it holds | Answers logged on 28 December |
|---|---|---|
| cdn-sites-assets.mziq.com | pictures and scripts of the web pages | 403, for its robots file |
| api.mziq.com | documents | 93 files sent; no robots file (404) |
| apicatalog.mziq.com | lists of documents | 4 lists sent; no robots file (404) |
| filemanager-cdn.mziq.com | documents | 2 files sent; no robots file (404 on 27 December) |

So the logs do not show the hosts with the documents refusing us. They were used for CAP on 27 December and for Largo on 28 December. A refusal outside these logs cannot be ruled out. No request was sent to any mziq.com host for this test.

## What is needed to go on

One of these, decided by the owner:

1. A ruling that PRIO's notes may be fetched, for private use, from `apicatalog.mziq.com`, `api.mziq.com` and `filemanager-cdn.mziq.com`. The refused host is not needed.
2. The notes downloaded by hand: the last three of each quarter from 2016 (for the averages) to 2019, and from 2023 to September 2026.

## Not done

- No rules and no scorer were written, so nothing is fixed in advance yet.
- No revenue was collected and no call was made to Quartr.
- The number of countable quarters (the finder says 15, perhaps 20) is unverified.

## What had been seen before

- **By the finder:** revenue by quarter for 2016 to 2026, and barrels sold for many months of 2018, 2019 and 2024 to 2026, never side by side. All of the last 8 quarters are likely affected, so a later pass would probably be capped at caution.
- **By this tester:** the finder's notes only. They quote revenue and the discount to the oil price for July to September 2026, and how far simple forecasts missed. No barrel count was seen.

## For a live forecast of October to December 2026

This needs the test first. Then: the notes for October, November and December (the last is due about 2 to 6 January 2027), the average Brent price for December (World Bank, early January), and the reported revenue of the last four quarters with the barrels sold in them. Results are expected about mid-March 2027. Both dates are the finder's and are unverified.

Forecasts of a reported figure, not investment advice.
