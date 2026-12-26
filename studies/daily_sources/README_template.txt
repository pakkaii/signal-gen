# Daily data sources: the combined list

Every free source we know of that is updated daily or faster (a few weekly or monthly ones are included because an idea needs them). The spreadsheet version, with direct data links, terms, history and how each was checked, is [daily_sources.csv](daily_sources.csv).

**{TOTAL} sources** ({DUP} repeated entries were merged). Each was sorted into one of these groups:

| Group | Sources | Meaning |
|---|---|---|
| Saved by our script | {SAVED} | Old values disappear or get rewritten, scripts are not barred, and no account is needed |
| Waiting for your decision | {WAIT} | Useful, but the site's terms leave script use unclear |
| Download any time | {ANY} | The source keeps its own history, so there is nothing to lose by waiting |
| Needs a free account from you | {ACC} | You would have to sign up; we never sign up for you |
| By hand only | {HAND} | The site refuses or forbids scripts, its rules are unclear, or it is not worth a script |
| Not useful for our ideas | {NOUSE} | In the spreadsheet only |
| Gone or moved | {GONE} | In the spreadsheet only |

**How far to trust this.** The list was checked on 17 December 2026 in two passes: one opened links and read terms, the second tried to reject the first one's picks. Real data came back from {OPENED} of the {TOTAL}. For {RULES} we read only the rules, the description or the file details. {REFUSED} refused or gave no usable answer, and {NOTASKED} were not asked, so those rest on our older source list. The spreadsheet says which is which. "Could forecast" is a possible use, not a result: the word in brackets is the test verdict so far. "Suggestion" means it is not in the ideas list.

## Saved by our script

`saver.py` saves these into `data/` on this computer. The data is not on GitHub, because most of these sources do not clearly allow republishing.

{T_SAVED}

**Credits.** OFV (Norway cars, CC BY 4.0, https://ofv.no/statistikk). EUROCONTROL (may be copied in whole or part with its notice, which the saver keeps beside the tables; may not be modified without permission). RDW. NASA FIRMS. Epoch AI (CC BY 4.0). Statistics Norway (CC BY 4.0). Eurostat. kworb.net, with numbers from Spotify. steamcharts.com. SteamSpy. The Tranco list. NYC Open Data. Airport Authority Hong Kong and DATA.GOV.HK. Taiwan Stock Exchange. US Department of Energy. Apple (app chart). Alberta Energy Regulator (AER; copies for private, non-commercial use, not an official version).

**Limits to remember.** The Tranco list includes rankings licensed for non-commercial use only. No licence was found for the New York or Taiwan files, and steamcharts.com states no terms at all. Apple's general website terms forbid robots; saving its one chart file a day is the owner's decision. CPKC's weekly files sit on s21.q4cdn.com, whose robots.txt answered 403; saving them is the owner's decision of 19 December 2026, for CPKC's files only. Keep the saved data for your own use.

### Using the saver

| To do this | Run this in this folder |
|---|---|
| Save whatever is due | `../../.venv/Scripts/python -I -X utf8 saver.py` |
| See when each source last worked | add `--list` |
| Save one source now | add `--only norway_cars` (or another name) |

It asks one site at a time with 7 seconds between requests, says it is a script, and checks each answer before saving it. If a site refuses, nothing more is asked of that site for the day; after three days of refusals in a row the site is switched off and the saver says so. A source with failures is taken up again the next day, asking only for what is missing. `test_saver.py` checks all this with made-up answers. A normal day takes about 15 minutes, mostly the Steam games.

**If it misses days.** Most weekly sources lose nothing. Hong Kong flights fill themselves in from the last 90 days. Norway cars, Steam prices and Apple's app chart lose the missed day for good.

## Waiting for your decision

{T_WAIT}

## Download any time

No daily saving needed. Only sources with a possible use are shown; {ANY2} more are in the spreadsheet.

{T_ANY}

## Needs a free account from you

Only sources with a possible use are shown; {ACC2} more are in the spreadsheet.

{T_ACC}

## By hand only

Only sources with a possible use are shown; {HAND2} more are in the spreadsheet.

{T_HAND}
