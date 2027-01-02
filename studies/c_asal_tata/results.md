# Automotive Stampings (India): quarterly revenue from Tata Motors' monthly vehicle sales

Tried on 2 January 2027. Nothing was scored, so there was nothing to review.

## Verdict

**Too few quarters to judge, because of access. Nothing was scored.** This says nothing about whether the idea works.

Automotive Stampings and Assemblies (ASAL) presses car body parts, mostly for Tata Motors. Tata prints its vehicle sales on the first days of the next month, two to five weeks before ASAL reports. The test needs Tata's old monthly notices, and today I could not reach them within the project's rules.

| Source | What happened | Quarters it gives |
|---|---|---|
| www.tatamotors.com, sales notices up to late 2025 | My first request for its list of pages (`/sitemap_index.xml`) was refused (403). The project's rule is that a 403 ends a site, so I sent nothing more | 0 |
| cars.tatamotors.com, car sales since the split in late 2025 | Robots open. Its terms (on tata.cars) say the material "may not be copied" or used beyond viewing the site. Closed | 0 |
| cv.tatamotors.com, truck sales since the split | Robots open, terms allow copies for personal use. Notices not opened: at most four quarters, and trucks only | 0 usable alone |
| Quartr | The newest 50 documents of Tata's car company are results papers, reports and call records. No monthly sales notice. By the listed dates, Tata's results papers came out after ASAL's own results in 10 of the 11 quarters since March 2024 (the exception is April to June 2024, five days before). They cannot stand in for an early count | 0 |
| autostampings.com, ASAL's results | Robots open, terms allow personal copies. An earlier list names a file for every quarter from March 2014 to December 2019 and from March 2024 to September 2026. None opened in this study | up to 31 outside 2020 to 2023, one side only |

The project needs at least 12 quarters outside 2020 to 2023 with both sides.

## What would reopen it

1. **A ruling on www.tatamotors.com.** The refusal was for one address that I guessed, not for a sales notice. On 26 and 27 December single notices under `/press-releases/` opened normally for an earlier scout, and robots allows that folder. Whether the 403 closes the whole site or only that address is the owner's call. I did not try a notice to find out.
2. **A list of the notices' addresses.** The site's own list sits under `/newsroom/`, which robots bars. Another permitted way to find them is needed.
3. **Permission from Tata Motors Passenger Vehicles** for car sales since October 2025. Without it, the count probably ends with July to September 2025: about 20 quarters from 2015 to 2019 and about 7 since 2024, if all the old notices exist. That is an estimate, not a check.

If it reopens, it should be cheap. The December 2019 notice shows the month, the same month a year earlier and the year to date for each class of truck. If all notices do the same for cars too, one notice per quarter may be enough, about 30 requests.

## Settled for a later test

`rules_draft.json` holds the choices, made without opening a revenue file or a sales notice. Main form: revenue of the same quarter a year ago times the growth in Tata's home sales of cars (electric included) plus small trucks and pickups, added as plain units. Last quarter as the base is a side form. The reason: each notice prints this year and last year side by side under one definition, so a changed layout does not break the growth.

## Doubts about the idea itself

These come from earlier notes, not from this study.

- Tata was only 51% to 59% of ASAL's revenue in the four years to March 2019.
- Scrap and tools were about a quarter of revenue in the year to March 2019, and tool sales come in lumps.
- ASAL wrote that Tata grew in models it does not supply.
- New plants from November 2023 make a year-ago base too low for much of 2024.
- One quarter of 2018 contains back-dated price changes.
- The earlier checker gave it about one chance in five.

## Slips

- I guessed the address that was refused. The project advises using a site's own lists.
- I opened the home pages of the two newer Tata sites to find their terms, so one page of each was read before its terms.
- net.py keeps 10 seconds between requests to one site, not between sites. A few requests to different sites were about one second apart.
- Quartr calls were logged by hand, with the time of logging.

## Sources and terms

- www.tatamotors.com and cv.tatamotors.com: "You may print copy of parts of the information in this section as you may reasonably require for your own personal use."
- autostampings.com allows storing files "for personal use" and forbids passing text on.
- The owner ruled that this project is private use. Pages are kept in `data/`, which is not tracked. No revenue or sales figure is listed here.
- Requests: see `requests_log.csv`. Quartr: 2 calls of 12.
- No figure for October to December 2026 was looked at, and no forecast was worked out.

Not investment advice.
