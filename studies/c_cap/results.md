# CAP (Santiago): mining revenue from Chile's customs file

**Independently reviewed on 28 December 2026** (review.md). The verdict did not change. Corrections are listed at the end.

## Verdict

**skip.** In 31 counted quarters the forecast built on customs dollars beat the hardest simple forecast 14 times (45%; the bar asks for half even for "build with caution").

**Why, in two sentences:** Customs dollars show what left the ports, but CAP's revenue also moves with later price corrections and freight, and since at least 2025 the customs file has shown each month's shipments one month late. So since 2024 a plain forecast from the company's yearly tonnage plan and the iron ore price has been closer in 9 of 11 quarters.

- Our average miss was smaller, 13.2% against 17.8%, but all of that gain comes from the port accident of 2018 and 2019. Without those five quarters ours is worse (13.6% against 12.5%).
- The last eight: 2 won.
- **How firm:** the word depends on one rival, and two more wins would have made it "build with caution". Against most other simple forecasts it would read "caution". Since 2024 our forecast is behind nearly every simple forecast that uses the company's plan, and ahead of those built on past revenue alone.
- **Second grade (do our extra steps help?): skip.** 16 of 31 won against the plain customs sum.

## What was tested

CAP owns CMP, which digs about 98% of Chile's iron ore (company slides). The customs service publishes the dollar value of exports by product and month. The question: does the iron ore line, added up for three months, tell CMP's quarterly revenue before CAP reports it?

- **Figure:** revenue of the mining arm CMP, in US dollars, as first printed in CAP's quarterly management analysis. Later quarters are the year to date less the previous year to date. "Mining product sales" is another line: it exists only in a spreadsheet that starts in 2020. The two ran within 2% of each other until early 2026 but were 13% and 15% apart in the second and third quarter of 2026: from then on the spreadsheet line leaves out freight and price corrections.
- **Main formula, fixed first:** customs dollars of the quarter x the usual gap between revenue and customs over the last four quarters x a price step. The price step is there because CMP revalues cargoes whose price is not final: half of the change in the iron ore price from quarter end to quarter end.
- **Rivals:** 9 plain rules and 4 readings of the company's yearly tonnage plan, each alone, with the iron ore price, and with the price and the same revaluation step (39 lines).
- **Hardest rival:** tonnes still to come in the company's yearly plan, split like last year, x revenue per tonne of the last four quarters, moved by the price. Where no plan was in print (2018, 2019), the average of the last four quarters moved by the price.

## Scores

| Quarters | Won | Our miss | Rival's miss |
|---|---|---|---|
| **All counted (31)** | **14 (45%)** | **13.2%** | **17.8%** |
| Last 8 | 2 | 16.0% | 14.6% |
| 2015 to 2019 (20) | 12 | 10.9% | 20.5% |
| 2024 to 2026 (11) | 2 | 17.5% | 12.9% |
| From 2016Q3, monthly publication announced (25) | 11 | 13.2% | 20.1% |
| From 2018Q4, list page known to exist (16) | 6 | 15.6% | 23.0% |
| Without the three partly seen quarters of 2026 (28) | 14 | 12.9% | 18.5% |
| Two months of customs only (31) | 11 | 20.4% | 17.8% |
| 2020 to 2023, for information, its own hardest rival (16) | 12 | 13.0% | 20.2% |

All rows but the last use the rival that was hardest over all 31 quarters. With the hardest rival picked for each cut, the page-known cut is 7 of 16 against 18.4%.

**Second grade (our steps against simpler uses of the same data):** 16 of 31 won against the customs sum taken as the revenue with no step at all (miss 14.5%). Our extra steps add little; in the last eight the plain sum was better (12.8% against 16.0%).

**Side versions:** year ago x customs growth 10 of 31, miss 19.7%; last quarter x customs change 11 of 31, 21.5%; main formula without the price step 14 of 31, 14.8%.

**One odd quarter:** taking out any single quarter leaves "skip" 27 times and "caution" 4 times, never better (hardest rival chosen again each time; with the same rival it is "skip" 31 times). The cut without the partly seen quarters also reads "caution", at exactly half won. "Skip" stands: the fixed count is all 31.

## Why it fails (looked at after the score)

- **Customs months run one month late.** The company prints its shipments by month from January 2025 on. The customs file shows almost the same tonnes, but one month later (correlation 0.99, average gap 3%; for the same month 0.15 and 40%). So the customs quarter holds the wrong three months. In 2015 to 2019 this delay does not show; when it began is not known.
- **Price corrections are large and jumpy.** Cargoes are sold at a provisional price and settled later. The company put the correction at minus 154 million dollars in the first quarter of 2024, when our forecast was 34% too high. Our price step catches only part of it.
- **Freight.** Until 2024 nearly all ore was sold without freight. In the first nine months of 2026, 65% of sales included it, and freight was 18% of revenue. Customs values leave freight out.
- **Together these explain nearly all of it.** With corrections and freight taken out and customs read one month later, the miss for 2024 to 2026 falls from 17.5% to 4.6%.
- **Not the reason:** other exporters (customs tonnes are 1% to 2% above the company's own) or the group's steel mill (sales at home were 6% to 8% of tonnes in 2014 to 2019).
- **The win was one accident.** When the ship loader at Guacolda II failed (November 2018), simple rules missed by up to 106%. Without 2018Q4 to 2019Q4, ours wins 10 of 26 and misses by more (13.6% against 12.5%).

**Can the delay be repaired?** Not in time. Reading customs one month later needs a file that comes about 45 days after the quarter. That is before the results only for the last quarter of a year (5 of the 31). This was found after the score and is not a result.

## Dates and lead

Results day: the day the company's file was made, which is the same as or earlier than publication (2016Q4: 30 January 2017). Customs day: assumed 14 days after the quarter, the latest of four real stamps (10 January 2023, 7 January 2025, 14 January 2026, 4 December 2026). Lead on that basis: 16 to 67 days.

**Main limit on the data: old customs release days are not proven.** Today's files for 2014 to 2021 carry stamps of 2019 and 2023. A customs notice of 30 September 2016 announces monthly publication from that day; before it, monthly figures by code are not shown to have been out. The verdict is skip in every such cut, so this does not decide it. Values also change later: the yearly totals in a file of March 2026 differ from the files used by up to 4%.

## Data

- **Customs service of Chile** (www.aduana.cl), exports by code and month in FOB dollars, codes 2601. Robots file lets scripts in. Terms: no ban on scripts; "Todos los derechos ... pertenecen al Servicio Nacional de Aduanas". Tables kept local.
- **CAP** (investor.cap.cl and its file hosts): 43 quarterly analyses. Terms: copies "for private and personal purposes only"; the owner ruled this is private use. Tables kept local. The file hosts api.mziq.com and filemanager-cdn.mziq.com have no robots file (answer 404).
- **World Bank Pink Sheet**, iron ore, cost and freight, spot, monthly.
- **Quartr**, owner's standing permission: results calendar and yearly plans (quartr_calls.csv).

All 43 typed revenue figures were found again by script in their own paper, and all 27 that could be checked were reprinted unchanged a year later.

## Order of work (UTC, 27 December 2026)

Rules and scorer 99b7469 (16:21); revenue table ef0c04d (16:30); customs inputs 1241cac (16:32); one more date cut 1b52ccd and first score def6fdd (both 16:36). The rules were fixed before any revenue figure was listed. The gaps are short.

## Slips

- While checking the layout of the customs files, after the revenue table was committed and before the inputs were, the January values of the iron ore lines showed on screen. No rule was changed after that except one extra date cut in the print-out.
- Versions tried: 1 main, 3 sides, 1 timing check, 2 shorter forms.
- Pages of the company's slides between those read may hold plan changes that were missed (second quarter of 2025, first quarter of 2026: unverified).

- Pointed out in review: the company's plans were listed by year in a script that is in git. They now sit in the private folder. Before the push on 28 December 2026 they were also taken out of the earlier commits and out of the frozen note (its other words are unchanged; the original is kept in `data/`).

## Corrected in review (28 December 2026)

- "Why it fails" rewritten: the one-month delay, freight and price corrections are now measured. The draft only guessed at the delay, and had the gap between customs and revenue as a cause in itself.
- The reason for the 13% and 15% gap in 2026 added.
- How firm the word is, and the second grade, added to the verdict.
- Ten more simple forecasts were tried. The closest, half the hardest rival and half last quarter moved by the price, misses by 16.5%. Ours beats it in 17 of 31, which would read "caution". A rival added in review may lower a verdict but not raise it, so "skip" stands.
- **Still unproven:** old customs release days, and the plans for 2024 and 2025, which were read from slides and not checked again.

## Next dates

October to December 2026: customs file expected between about 7 and 14 January 2027; results about 5 March 2027 (Quartr's calendar, not confirmed). No live forecast is proposed.

Forecasts of a reported figure, not investment advice.
