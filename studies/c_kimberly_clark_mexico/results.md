# Kimberly-Clark de Mexico: gross margin from the peso one to two quarters back (26 December 2026)

**Verdict: not testable for now, too few quarters.** Only 11 countable quarters can be read from places we may use; 12 are needed. Nothing was forecast or scored, and no exchange rate, pulp or shelf price data was downloaded.

**The figure.** Gross margin is the part of each peso of sales left after paying to make the goods sold: gross profit / net sales.

**The idea.** Pulp, resin and energy are priced in dollars, the goods sell in pesos. A weaker peso one to two quarters back should lower the margin now.

## What exists

| Quarters | Where | Can we read them? | Countable |
|---|---|---|---|
| 2015 to 2019 | Company site, stock exchange, regulator | No, see below | 0 |
| 2020 | Only as last year's column in the 2021 releases | Not a first print | 0 (year excluded anyway) |
| 2021 to 2023 (12) | Quartr, one results release each | Yes | 0 (years excluded; usable to fit a slope) |
| January 2024 to September 2026 (11) | Quartr, one results release each | Yes | **11** |

- **Correction to our notes.** They say Quartr has nothing before mid 2016. It has nothing before January to March 2021: a search for documents up to 31 March 2021 returned none, and the first results event is dated 23 April 2021.
- **Checked:** one release was opened, for [January to March 2021](https://web.quartr.com/m/documents/1885488), a quarter that would never be counted. It prints net sales, gross profit and the margin. The 11 countable releases are listed on Quartr but were not opened.

## Why 2015 to 2019 cannot be read

| Place | What happened | Status |
|---|---|---|
| www.kimberly-clark.com.mx (company) | robots.txt answered 403 with a bot check | Refused, not tried again |
| www.bmv.com.mx (Mexican stock exchange) | robots.txt is empty; the [legal notice](https://www.bmv.com.mx/es/aviso-legal) forbids copying, parsing and any reproduction, for profit or not, without written consent | Barred. No filing opened |
| www.biva.mx (second exchange, mirrors the regulator's files) | robots.txt answered 403 with a bot page | Refused |
| www.otcmarkets.com (US trading venue) | robots.txt answered 403 | Refused |
| stivconsultasexternas.cnbv.gob.mx (regulator's public lookup) | Its security certificate could not be verified, with two sets of root certificates. We did not switch the check off | Never reached; robots and terms unread |
| Brokers' notes | One search found no archive for these years | Nothing found |

## What would unlock it

1. **Ask the company** (investor relations; the contact is printed at the end of each release) for its quarterly releases from 2015 to 2019 and leave to use them privately. This is the best route: up to 20 more quarters. If the first 12 are kept back to fit a slope, about 8 of them could be counted, 19 in all.
2. **Or ask the exchange** (BMV, Direccion de Informacion y Estadistica, named in its legal notice) for written consent to read this one company's filings by script.
3. **Or the owner opens the regulator's lookup in a browser** and reads its terms. If they allow use, the files could be saved by hand.
4. **Or wait.** October to December 2026 is due about 20 January 2027 by Quartr's calendar and would be the 12th quarter. That is the bare minimum, one spell of peso moves, with a slope fitted on 2021 to 2023 only. We would not trust a pass on it.

## If it is ever tested

- **Already seen, so not blind.** One web search summary gave the margins of seven countable quarters: January to March and July to September 2024; January to March and July to September 2025; and all three quarters of 2026. The idea files also gave nine-month margins for 2025 and 2026. **Only the older quarters would be a clean test.** The summary also gave July to September 2023, and the opened release gave January to March 2021 and 2020; those years are excluded.
- **Rivals to name:** last quarter; year ago; average of the last four; last quarter plus the last change; any company number or remark that pins the margin; and the plain peso change with lag and slope chosen from earlier quarters only.
- **Hedging:** the idea notes say the company fixed the rate for half its dollar purchases in early 2025. The peso term should be cut wherever such a hedge was announced beforehand.
- **Pulp:** the World Bank's monthly price file on our disk has no pulp price. Brazil's export value per tonne is a possible stand-in, not checked here.
- **Shelf prices:** the terms of Mexico's statistics office (INEGI) were not opened, because the test stopped first.

## Rules

- **Slip:** the search that showed the seven margins named the company's results and asked for gross margin. Its answer drew on exchange filings, minutes after we had read that the exchange bars copying. None of those figures is kept here. Later searches left that site out.
- The page with the exchange's legal notice was saved to read it, then deleted.
- Robots files were each fetched alone. Every request is in `requests_log.csv`. Quartr: four calls, one at a time, none refused.
- Nothing was frozen, because no forecast rule was needed.
