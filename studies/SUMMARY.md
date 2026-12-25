# What the tests found (20 November 2026, store-count round 2 added the same day)

> **Later change, 25 December 2026:** Airbus, Outback, Fastned and B&M are now "too few quarters". See the [source check](SOURCE_CHECK_2026-12-25.md).

Seven tests were run on real, free data: the six market studies in `market_studies.md` and a store-count test. Each has its own folder with the scripts that downloaded the data, the analysis, and a `results.md` written in plain language. The result for each affected idea is now in the `test result` column of `ideas.csv`.

| Test | Verdict | The key number | What it changes |
|---|---|---|---|
| 1. Pests and diseases against prices | Weak | Months with 5m+ US hens lost to bird flu were followed by egg prices up 15.4% over 3 months (0.5% otherwise), but only 6.0% and not reliable without 2022-23. First detections predicted nothing. | Cal-Maine: use hens lost, with caution. Dole, Deoleo, FMC, UPL: skip for now. |
| 2. Crop conditions against yields | Weak in Iowa, useful nationally | July crop condition explains 65 to 68% of corn yield misses in Illinois and the US, 35 to 55% without the 2012 drought; in Iowa only 5% without 2012. | Grain ideas: build with caution in regions that are tested first. Sao Martinho, Vylor: skip. |
| 3. Gas storage against gas prices | Supported for the level, weak for timing | Outside 2020-23, the storage gap explains about half the price level (R2 0.45) but none of the monthly moves or the next 3 months. | Equinor, Var Energi, Yara: caution. Centrica, Uniper: skip. |
| 4. Rig count against oil output | Weak since 2019 | Rigs led output by 6 to 9 months in 2012-18; since 2019 they explain 3% or less of US crude output changes. Still holds in gas basins. | Drillers: caution. Halliburton, Diamondback, Permian Resources: skip as rig-led ideas. |
| 5. German truck mileage against industrial production | Weak | Monthly correlation -0.02 without 2020-23; adds nothing beyond the EU business survey. | Traton, KION, thyssenkrupp, BASF: skip. DHL: caution. |
| 6. Baltic ship traffic against plant output | Not supported for Neste | Tanker calls fell 44 to 46% in each big shutdown, but all three were announced months ahead. | Neste: skip. Orlen, HHLA, UPM: untested, caution. |
| 7. Store-finder counts against reported openings | Supported for 3 chains after review | **Independent review, 22 November 2026: only Outback, Fastned and B&M still pass; Ross, Burlington, Shake Shack, McDonald's Japan, Dollarama, Accor and Sweetgreen were downgraded (see `REVIEW_OF_PASSES.md`).** As first recorded: 58 chains in two rounds. Worth building for 11: Ross 14 of 14, Burlington 10 of 10, Fastned 12 of 13, Shake Shack 11 of 12, Outback 14 of 17, B&M 13 of 16, McDonald's Japan 12 of 15, Dollarama 9 of 11, Accor 11 of 14, Action 7 of 8, Sweetgreen 8 of 10. Known 16 to 45 days before the company reports. Skip, no lead or not testable for most of the rest. | 44 tested store-count ideas added (9 in round 1, 35 in round 2); test results on 3 more existing rows. |

## Ten company tests (added 20 November 2026)

Ten of the highest-ranked untested ideas were tested company by company, using the method in `COMPANY_TEST_BRIEF.md`. Folders are `studies/c_<company>/`.

| Company | Verdict | The key number |
|---|---|---|
| Airbus | Worth building (confirmed on review) | Price-weighted deliveries won 23 of 25 quarters (15 of 17 without 2020-23); average miss 5% against 25%. Against the harder simple forecast, 22 of 25. |
| CEZ (nuclear, Q1 to Q3) | No lead (first recorded as worth building) | Czech nuclear output won 33 of 34 quarters; average miss 0.1% against 9.5%. The review found that CEZ's own plant bulletins give nuclear output every working day, so there is no lead in any quarter. |
| PBF Energy | Caution | Crack spreads cut the average miss by 40%, but won 21 of 39 quarters. |
| CF Industries | Caution | World urea price cut the average miss by 30%, but won 20 of 36 quarters. |
| Galaxy Entertainment | Caution | Macau revenue won 23 of 30 quarters, but 7 to 9 of 14 without 2020-23. |
| Avis Budget Group | Caution | Car rental price index won 25 of 39 quarters, with most of the edge in 2020-22. |
| EVgo | Caution | Station database won 9 of 13, but it is a re-dated snapshot. |
| Builders FirstSource | Skip | Housing starts lost in every version. |
| Far East Hospitality Trust | Skip | The last month of hotel data comes out after the trust reports. |
| Cameco | No lead | Cameco's own sensitivity table forecasts better. |

## The pattern across all seven

1. **Crisis years carry most market-level results.** In four of the six market studies, the link mostly disappears without 2020 to 2023 or without one disaster year. Always test without them.
2. **A signal that only confirms what the company already announced is worth nothing.** Neste's shutdowns and Dino Polska's store counts were both visible, and both were already public.
3. **The free data breaks quietly.** Store-finder scrapers froze or changed scope for Wingstop, Dollar General, Burlington and Greggs. Check every signal against the company's last reported figure before trusting it.
4. **The strongest result came from the most direct measure.** Counting a chain's own listed stores beat every market-wide indicator tested. Signals that measure the company itself are worth more than signals that measure its market.

## Data gaps worth a free key

You would need to register for these yourself; none was used:
- **AGSI gas storage key:** daily storage by country, in place of the monthly figures used in test 3.
- **USDA Quick Stats key:** county-level crop data for test 2.
- **EIA API key:** regional oil production after 2024 for test 4.
- **Destatis GENESIS login:** the official monthly truck toll series for test 5.

## One process note

For test 1, the agent downloaded the USDA bird flu detection list through the in-app browser, which saved a file to your Downloads folder before it was moved into `studies/1_pests_and_prices/data/`. It should have asked first. The file is a plain CSV from a US government dashboard.
