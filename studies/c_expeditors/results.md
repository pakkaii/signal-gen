# Expeditors: ocean margin from OOCL and Kuehne+Nagel (26 December 2026)

**Verdict: skip.** Our formula missed by 7.1% on average. A plain rule using OOCL's price missed by 5.7%, and simply repeating last quarter by 6.6%. We won 14 of 31 quarters, and 1 of the last 8.

**Question.** Expeditors buys space on ships and resells it. Do two companies that report earlier show its ocean net revenue first? That figure is what Expeditors keeps from ocean freight after paying the ship lines: $241m in July to September 2026.

**Short answer: both were out earlier, but our way of using them did not help.** We assumed that rising freight rates squeeze Expeditors at first. The data say otherwise: the weight our formula gave that idea peaked at 0.25 in 2017 and ended at 0.04, close to nothing.

| Quarters | Our miss | Hardest simple forecast | Won |
|---|---|---|---|
| **Counted (31)** | **7.07%** | **5.73%** (plain OOCL price with boxes) | **14 of 31** |
| Last 8 counted | 11.92% | 6.58% (same) | 1 of 8 |
| 2015 to 2019 (20) | 4.76% | 5.00% (average of last four) | 12 of 20 |
| 2024 on (11) | 11.27% | 6.69% (plain OOCL price with boxes) | 2 of 11 |
| Without July to September 2026 (partly seen beforehand) | 6.54% | 5.55% (same) | 14 of 30 |
| 2020 to 2023, not counted (16) | 9.85% | 6.70% (same) | 7 of 16 |

**Other simple forecasts, counted quarters:** plain OOCL price 6.39%; last quarter 6.61%; long-route price with boxes 6.66%; average of last four 7.77%; last plus last change 9.45%; year ago x latest growth 9.61%; average of the same quarter in two years 11.43%; year ago 11.64%.

## The method

All fixed before any Expeditors report from 2015 on was opened. Four versions; the first decides.

| Version | Quarters | Miss | Won |
|---|---|---|---|
| **Main:** average of the next two, or OOCL alone where Kuehne+Nagel was not out | 31 | 7.07% | 14 |
| OOCL: last quarter x boxes x price squeeze | 31 | 8.20% | 10 |
| Kuehne+Nagel: last quarter x growth of its sea gross profit in dollars | 20 | 7.18% | 8 |
| Last quarter x OOCL's boxes only | 31 | 7.60% | 12 |

**Order:** rules and scorer (4383b0a), inputs (92f225a), one run saved unchanged (`out_first.txt`, 33b4cc5). Later looks are in `checks.py`.

## A clue, found afterwards

The rival that beat us uses OOCL too: last quarter x OOCL's change in boxes x about 0.7 of its price change. Against forecasts without OOCL it missed by 5.73% against 6.61%, winning 16 of 31 and 5 of the last 8.

- **That would read "build with caution", but it does not count.** We picked it after seeing the scores.
- **It is fragile.** Without July to September 2026 it falls to skip (5.55% against 5.97%). So it does in 4 of 31 leave-one-out trials.
- **From 2015 to 2019 it lost** to the average of the last four (5.21% against 5.00%).
- Only new quarters can settle it.

## Timing

Both dates are printed on the documents; Expeditors' is its first results filing. All 47 OOCL notices from 2015 on and 44 Kuehne+Nagel releases were read. Expeditors' own printed date was on 33 of the 55 pages read; 31 matched the filing, one was a day late and one had a wrong year. Every quarter is in `timing.csv`.

| Results for | OOCL earlier by | Kuehne+Nagel earlier by |
|---|---|---|
| January to March | 4 to 28 days | 7 to 14 |
| April to June | 11 to 34 | 8 to 21 |
| July to September | 11 to 32 | 12 to 22 |
| October to December | 11 to 46 | **never: 7 to 15 days later** |

Our formula's lead: 4 to 46 days, 12 in the middle. OOCL alone: 22 in the middle. For July to September 2026: OOCL 9 October, Kuehne+Nagel 22 October, Expeditors 3 November.

## Does Expeditors give hints?

**No number that fixes the ocean figure was found.**

- We read ten sets of its published answers to investors, May 2022 to August 2026. One says "We do not provide guidance". They describe the market in words only.
- On 17 January 2020 it gave a range for total operating profit, with no ocean figure.
- Earlier answers (2014 to 2021) are not on its site and were not read.

## One unusual quarter

July to September 2026 jumped 35% on the quarter before. We missed by 22.9%, the plain OOCL rule by 11.3%. Leaving out any single quarter still gives skip, 31 times out of 31.

## Doubts

1. **Kuehne+Nagel bought IMC in January 2025.** It prints IMC's sales but not its gross profit, so our rule could not remove it. Without that quarter: 6.87% against 5.83%, still skip.
2. **OOCL's routes and customers differ** from Expeditors'.
3. **No change of definition was found:** every reprint a year later matched to within $2,000.

## Sources, terms and slips

- **[Quartr](https://web.quartr.com/m/documents/3672786):** Expeditors' releases; link and page per quarter in `expeditors.csv`. All 76 adding-up checks agree, except six explained by a 2021 reprint that moved revenue and cost equally.
- **data.sec.gov:** filing dates. www.sec.gov was not used.
- **OOCL's notices** come from the Hong Kong exchange's news site. The owner reported written permission on 21 December 2026; we have not seen it.
- **Kuehne+Nagel:** newsroom.kuehne-nagel.com. Its robots file allows these pages; we found no terms of use.
- **European Central Bank:** exchange rates.
- OOCL's and Kuehne+Nagel's tables and our forecasts by quarter stay on our computer; fingerprints are in `inputs_sha256.txt` and `full_outputs_sha256.txt`.
- **Refused:** a.storyblok.com, which holds Kuehne+Nagel's older accounts, refused its robots file (403). We stopped, so Kuehne+Nagel is used only from April 2016. Its investor relations team could allow it, adding about four quarters. Shanghai Shipping Exchange is barred and was not used.
- **Seen beforehand:** third-party figures for July to September 2026 (total revenue and total transport cost), and the general memory that ocean profits peaked in 2021 and 2022.
- **Slips:**
  - One Kuehne+Nagel page was fetched before we looked for its terms.
  - We opened www.expeditors.com's home page to find its terms, then saw that its robots file bars several AI robots by name, Anthropic's included. Nothing more was taken there. Its investor site is a separate host with no robots file; its terms cover copyright only.
  - Quartr asked us to slow down twice. Each page was asked for once more, later. After the first, we waited about four minutes, not five, before another page.

## Next

Results for October to December 2026 are expected on 16 February 2027. **No signal forecast is possible today:** OOCL's notice is due in January and Kuehne+Nagel's comes too late. To beat: last quarter, $241.3m. If the clue is followed, fix the plain OOCL rule in writing before OOCL's January notice.

Forecasts of a reported figure, not investment advice.
