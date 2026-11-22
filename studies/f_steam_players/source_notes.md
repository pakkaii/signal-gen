# Steam players: source scout notes (22 November 2026)

Test app for every request: Crusader Kings III (Steam app id 1158310). User-Agent "research-script/1.0". No bulk download was made.

## Usable by script
- **steamcharts.com** `/app/<appid>` (HTML table: one row per month with average players, peak players) and `/app/<appid>/chart-data.json` (peak players: one point per month for the whole life, one per day for about the last 60 days, one per hour for the last 30 days). History from the game's release or July 2012, whichever is later. robots.txt returns 404 (no rules); no terms page, only About and Privacy. Newest hourly point was under an hour old; October 2026 row present on 22 Nov. Wait 5 s between requests.
- **Steam store review histogram** `store.steampowered.com/appreviewhistogram/<appid>?l=all`: positive and negative reviews per month over the game's life (rollup_type "month"; 75 rows for the test app) plus the last 30 days by day. Includes the current part-month. store robots.txt does not disallow the path. Wait 5 s.
- **Steam store appdetails** `store.steampowered.com/api/appdetails?appids=<appid>&cc=us&l=english`: release date, current price and discount, DLC list (33 for the test app), total recommendations. Current snapshot only, no history.
- **Wikimedia pageviews** REST API: monthly or daily, from July 2015; the current part-month is included, so drop it.
- **Mendeley dataset ycy3sy3vj2** (CC BY 4.0): player counts for 2,000 apps, 14 Dec 2017 to 12 Aug 2020, and daily prices 7 Apr 2019 to 12 Aug 2020. Useful only as a cross-check of steamcharts and for old discount history.
- **SteamSpy API** (no key, robots allow all, 1 request per second): owner range and current figures only. No history, so not a signal.

## Caveat the owner should decide on
The Steam Subscriber Agreement section 4.C says "You may not use any form of scripts, bots, macros, or other non-human-controlled systems" to interact with Content and Services on Steam. It sits in the cheating and conduct section, its examples are about accounts and gameplay, and the agreement binds people who register an account; it does not mention reading store pages. robots.txt allows the two store paths. Reading is a judgment call: keep it to one request per app, no login, or drop the two store endpoints and rely on steamcharts.

## Blocked
- **api.steampowered.com** (GetNumberOfCurrentPlayers): robots.txt is "Disallow: /" and the Web API terms are built around a registered key. Not scripted. Current-only anyway.
- **store appreviews** `/appreviews/<appid>?json=1`: redirected (302) to the store home page for the script on two tries. Not usable; the histogram covers it.
- **SteamDB**: forbids automation.
- **Gamalytic**: API answered 403 "This endpoint requires an API key".
- **IsThereAnyDeal**: API answered 403 "Missing api key". No discount history without registering.
- **Video Game Insights**: now redirects to app.sensortower.com (paid product).
- **TwitchTracker**: terms say "Scraping is prohibited"; robots.txt disallows /api/.
- **SullyGnome**: About page asks "Please do not scrape this site".
So there is no free, lawful Twitch hours-watched history in this run.
