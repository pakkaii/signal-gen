# Checkpoint audit, 18 December 2026

Six independent auditors (none of whom did the original work) re-checked the tests of 17 and 18 December: the testing method across studies; Verbund and Suburban Propane; Hexcel and Mid-America Apartment Communities; Genting Singapore and Orsted; Antofagasta and the airline batch; and the records (ideas list, README, logs, queue, daily-source list).

## What held
- **No use of future data** in any study: every simple forecast, drift and fit used only figures released before each forecast's date.
- **Every recorded number reproduces** from the saved data, and the auditors' own rebuilt forecasts matched to the unit for the quarters they rebuilt.
- **Company figures match their sources** in every spot check (Verbund 13 running totals, all 50 Hexcel figures, 20 Antofagasta prices, Genting and Orsted quarters in Quartr).
- **Units, periods and time zones are right** (for example Antofagasta's converted copper averages match the company's own stated averages).
- **No verdict flips** under stricter or looser ways of choosing the hardest simple forecast.

## What changed
| Company | Was | Now | Why |
|---|---|---|---|
| Orsted | Failed | Not testable | The signal fixed in advance (four countries) could not be built cleanly: free UK offshore data breaks in 2022. The three-country check was chosen afterwards. |
| TUI | Too few quarters ("promising") | Not testable | No form was fixed for TUI before scoring; the fixed airline form won 5 of 11. |
| Antofagasta | Caution | Failed (skip) | The simple forecasts ignored the same year's half-year price; with it, the fixed method wins 8 of 19. The side form (1.3% miss, 14 of 14) is tested forward from full-year 2026. |
| Suburban Propane | Caution, weakly | Caution, weakly (numbers corrected) | The reader skipped fourth-quarter figures; corrected: 15 of 27, outside 2020 to 2023 11 of 19, 5.5% against 7.2%. |

Icelandair and Verbund stay "build with caution": both meet the bar, but written protocol rules hold them there (Icelandair: one flipped month fails the recent bar; Verbund: the record before the last 8 quarters fell short). Their records now cite those rules.

## Rules written into the protocol
Caution versus skip (at least 10% smaller miss and at least half the periods won outside 2020 to 2023); the newest published figure is always a simple forecast; "not testable" when the fixed signal cannot be built cleanly or no form was fixed; "outside 2020 to 2023" by calendar date; the hardest simple forecast for the last 8 periods fixed before them; periods with under 75% of signal readings dropped. See `studies/DEEP_TEST_PROTOCOL.md`.

## Other fixes
- Your local Windows folder path was removed from two committed output files.
- Wording corrected in seven study write-ups (each now has a "Corrections after the 18 December 2026 audit" section).
- The daily-source list was rebuilt so its labels carry the current verdicts.
- Antofagasta's forward script now fits on the same years as the scoring script and keeps a dated copy of each download.

## Known, not fixed here
Older records predating this round (Cameco and Robert Half shown as 'no lead' in two README tables; Okuma and Sands China in the test queue) still show pre-review verdicts; ideas.csv itself is correct. Derived quarterly sums of third-party data (Zillow, Energy-Charts, Elexon, Singapore arrivals) are committed in `quarters.csv` files; raw downloads are not.
