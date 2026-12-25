"""Results of the tests run on real data (20 Nov 2026), applied to ideas.csv by build_ideas.py.

TEST_RESULT:  one line per row, keyed by the exact company name, shown in the "test result" column.
OVERRIDES:    field changes for rows whose scores the tests changed.
NEW_ROWS:     store-count ideas for chains that passed or were tested, added as batch 5.
"""
from ideas_data2 import R

S1 = "Market study 1 (studies/1_pests_and_prices): "
S2 = "Market study 2 (studies/2_crop_conditions): "
S3 = "Market study 3 (studies/3_gas_storage): "
S4 = "Market study 4 (studies/4_rig_count): "
S5 = "Market study 5 (studies/5_german_truck_toll): "
S6 = "Market study 6 (studies/6_baltic_shipping): "
ST = "Store-count test (studies/store_counts): "

TEST_RESULT = {
    "Cal-Maine Foods": S1 + "build with caution. Months with 5m+ hens lost were followed by egg prices up 15.4% over 3 months (0.5% otherwise), but only 6.0% and not reliable without 2022-23. Use hens lost, not first detections.",
    "Dole plc": S1 + "skip for now. Too few dated banana disease events to test.",
    "Deoleo": S1 + "skip for now. Too few dated olive disease events to test.",
    "FMC Corporation": S1 + "skip for now. Pest events were not linked to chemical demand.",
    "UPL Limited (India)": S1 + "skip for now. Locust data too thin to test.",
    "Sao Martinho": S2 + "skip for now. US corn test was weak in Iowa; its cane regions were not tested.",
    "Vylor (seed business spun out of Corteva on 1 Oct 2026)": S2 + "skip for now. Crop condition explains yield, not seed sales.",
    "GrainCorp": S2 + "build with caution. Crop condition beat trend for US and Illinois corn but not Iowa; Australia not tested.",
    "SLC Agricola": S2 + "build with caution. Link holds in Illinois and the US total; Brazil not tested.",
    "Adecoagro": S2 + "build with caution. Link holds in Illinois and the US total; its regions not tested.",
    "The Andersons": S2 + "build with caution. US corn condition explains 65% of yield misses nationally, 35% without 2012.",
    "Bunge Global": S2 + "build with caution. Link holds in the US total; its other regions not tested.",
    "Equinor": S3 + "build with caution. Storage gap explains about half the gas price level outside 2020-23, but not its monthly moves.",
    "Var Energi": S3 + "build with caution. Storage gap explains price level, not timing; part of its gas is sold at fixed prices.",
    "Yara International": S3 + "build with caution. Storage gap explains price level, not timing.",
    "Centrica": S3 + "skip. Hedging blurs the price link and its storage site may close.",
    "Uniper": S3 + "skip. Hedging blurs the price link; almost no free float.",
    "Helmerich & Payne": S4 + "build with caution. Rigs no longer lead oil output since 2019 (R2 under 0.03 for US crude); its revenue is the public rig count itself.",
    "Patterson-UTI Energy": S4 + "build with caution. Same as Helmerich & Payne, and it publishes its own monthly rig count.",
    "Liberty Energy": S4 + "build with caution. Rig link faded since 2019; a frac-crew count was not tested.",
    "Halliburton": S4 + "skip as a rig-led idea. Rigs no longer lead output since 2019.",
    "Diamondback Energy": S4 + "skip as a rig-led idea. Permian link fell from R2 0.37 (2012-18) to 0.16 (2019-23).",
    "Permian Resources": S4 + "skip as a rig-led idea.",
    "Traton (MAN, Scania)": S5 + "skip. Truck mileage has no monthly link to industrial production outside 2020-23 (correlation -0.02).",
    "KION Group": S5 + "skip. No market link outside the 2020 shock.",
    "thyssenkrupp": S5 + "skip. No market link outside the 2020 shock.",
    "BASF": S5 + "skip.",
    "DHL Group": S5 + "build with caution. Quarterly link is moderate (0.49 without 2020-23); parcels pay no truck toll.",
    "Neste": S6 + "skip. All three big tanker-call drops at its port were maintenance it had announced months earlier.",
    "Orlen": S6 + "build with caution. Not tested; the Neste test suggests drops will mostly be planned maintenance.",
    "HHLA (Hamburger Hafen und Logistik)": S6 + "build with caution. Not tested; check it is still listed.",
    "UPM-Kymmene": S6 + "build with caution. Not tested.",
    "DFDS": S6 + "skip. It publishes its own monthly volumes.",
    "Tallink Grupp": S6 + "skip. It publishes its own monthly volumes.",
    "Dutch Bros": ST + "build with caution. Count within 1% of reported; beat the simple forecast in 10 of 16 quarters; known about 37 days before the company reports.",
    "Cava Group": ST + "not testable yet: only 6 quarters with a usable store-finder count.",
    "Five Below": ST + "skip as an openings forecast. Beat the simple forecast in only 8 of 16 quarters.",
    "Wingstop": ST + "build with caution. Beat the simple forecast in 7 of 12 in-step quarters; the scraper stopped picking up new restaurants in 2025.",
    "Shake Shack": ST + "worth building. Beat the simple forecast in 11 of 12 quarters; known about 36 days before the company reports.",
    "Dino Polska": ST + "no lead. Count matches, but Dino publishes its own count 2 to 5 days after each quarter.",
    "3i Group": ST + "worth building with caution. Action count beat the simple forecast in 7 of 8 quarters, but 3i's own update gives the count close to release.",
    "Zabka Group": ST + "skip as a store-count idea. The store count beat the simple forecast in only 3 of 7 quarters; cannibalisation itself was not tested.",
}

OVERRIDES = {
    "Dutch Bros": {"quarters testable": "17 (tested 20 Nov 2026)", "score: quarters testable": 4},
    "Five Below": {"quarters testable": "18 (tested 20 Nov 2026)", "score: quarters testable": 4},
    "Shake Shack": {"quarters testable": "15 (tested 20 Nov 2026)", "score: quarters testable": 3},
    "Wingstop": {"quarters testable": "15 (tested 20 Nov 2026)", "score: quarters testable": 3},
    "Dino Polska": {"quarters testable": "10 (tested 20 Nov 2026)", "score: quarters testable": 3,
                    "company's own earliest disclosure": "A store-count press release 2 to 5 days after each quarter end (for example 3,283 stores at 30 Sep 2026), then the quarterly report about 37 days after.",
                    "days of lead": "About 0: the company publishes its own count within days", "score: lead": 1},
    "3i Group": {"quarters testable": "10 (tested 20 Nov 2026)", "score: quarters testable": 3},
}


def _store_row(industry, company, ticker, reported, own, lead, quarters, pitfall, scores, link):
    return R(industry, company, ticker,
             f"Number of stores at period end and net openings in the period ({reported})",
             "The change in the chain's own store-finder count between the first and last weekly All The Places run of the period.",
             "All The Places",
             "The rise in listed locations over the period is the period's net openings, which the company reports; tested against its own figures from 2022 to 2026.",
             own, lead,
             "Over 75% of the figure itself; it says nothing about sales per store",
             "Weekly runs with location counts from November 2021 (258 runs to 14 Nov 2026)",
             quarters, "Weekly", pitfall,
             "None for the data (public domain). Check each quarter that the scraper still matches the company's last reported count.",
             scores, link)


NEW_ROWS = [
    _store_row("Off-price clothing retail", "Burlington Stores (store count)", "BURL, NYSE", "1,287 stores at 1 Aug 2026",
               "Quarterly earnings release about 26 days after quarter end, with the store count.",
               "About 26", "11 in step (tested)",
               "The scraper's count halved in mid-2026 after a change on its side, so it must be checked against the last reported figure before use.",
               (3, 5, 3, 4, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_b.csv for the company sources"),
    _store_row("Electric-vehicle charging", "Fastned (station count)", "FAST, Euronext Amsterdam", "451 stations at 30 Sep 2026",
               "Quarterly trading update about 16 days after quarter end, with the number of operational stations.",
               "About 16", "14 in step (tested)",
               "Openings are 7 to 26 stations a quarter, so a single station listed early or late moves the result.",
               (2, 5, 3, 4, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_b.csv for the company sources"),
    _store_row("Fast-casual restaurants", "Sweetgreen (restaurant count)", "SG, NYSE", "about 290 restaurants in 2026",
               "The total restaurant count first appears in the quarterly filing, one day after the earnings release, about 40 days after quarter end.",
               "About 40", "12 in step (tested)",
               "The store finder lists about 18% fewer restaurants than Sweetgreen reports, so use the change, not the level; openings are only about 6 a quarter.",
               (3, 5, 3, 4, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_a.csv for the company sources"),
    _store_row("Fast-casual restaurants", "Portillo's (restaurant count)", "PTLO, Nasdaq", "109 restaurants at Q3 2026",
               "Quarterly earnings release about 39 days after quarter end.",
               "About 39", "18 in step (tested)",
               "It opens only about 2 restaurants a quarter, so the count says little about revenue.",
               (3, 5, 4, 4, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_a.csv for the company sources"),
    _store_row("Fast-casual restaurants", "Chipotle Mexican Grill (restaurant count)", "CMG, NYSE", "4,267 owned restaurants at Q3 2026",
               "Quarterly earnings release about 26 days after quarter end.",
               "About 26", "16 in step (tested)",
               "Beat the simple forecast in only 5 of 13 quarters: the scraper's count jumps between quarters by more than real openings.",
               (3, 5, 4, 4, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_a.csv for the company sources"),
    _store_row("Sporting goods retail", "Academy Sports (store count)", "ASO, Nasdaq", "327 stores at 1 Aug 2026",
               "Quarterly earnings release about 38 days after quarter end.",
               "About 38", "11 in step (tested)",
               "Beat the simple forecast in only 4 of 10 quarters; it opens only about 4 stores a quarter.",
               (3, 5, 3, 4, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_a.csv for the company sources"),
    _store_row("Discount retail", "Dollar General (store count)", "DG, NYSE", "21,148 stores at 31 Jul 2026",
               "Quarterly earnings release about 32 days after quarter end.",
               "About 32", "18 in step but frozen (tested)",
               "The scraper sat frozen at 20,505 for over a year while the company kept opening stores; beat the simple forecast in only 6 of 16 quarters.",
               (3, 5, 4, 2, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_b.csv for the company sources"),
    _store_row("Bakery chain", "Greggs (shop count)", "GRG, London Stock Exchange", "2,796 shops at 26 Sep 2026",
               "Trading update about 4 days after each period end, with the shop count.",
               "About 0: the company publishes within days", "6 in step (tested)",
               "The scraper's count fell by a quarter twice and recovered, and Greggs reports within days anyway.",
               (1, 5, 2, 2, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_b.csv for the company sources"),
    _store_row("Fuel retail", "Murphy USA (store count)", "MUSA, NYSE", "1,808 stores at Q3 2026",
               "Quarterly earnings release about 32 days after quarter end.",
               "About 32", "13 in step (tested)",
               "The store finder misses about 9% of stores (probably the QuickChek brand), and openings are only about 3 a quarter; beat the simple forecast in 3 of 11.",
               (3, 5, 3, 4, 4),
               "https://github.com/alltheplaces/alltheplaces ; see studies/store_counts/data/reported_b.csv for the company sources"),
]

TEST_RESULT.update({
    "Burlington Stores (store count)": ST + "worth building. Beat the simple forecast in 10 of 10 in-step quarters.",
    "Fastned (station count)": ST + "worth building. Beat the simple forecast in 12 of 13 quarters.",
    "Sweetgreen (restaurant count)": ST + "worth building. Beat the simple forecast in 8 of 10 quarters.",
    "Portillo's (restaurant count)": ST + "build with caution. Beat the simple forecast in 11 of 17 quarters, but openings are tiny.",
    "Chipotle Mexican Grill (restaurant count)": ST + "skip. Beat the simple forecast in 5 of 13 quarters.",
    "Academy Sports (store count)": ST + "skip. Beat the simple forecast in 4 of 10 quarters.",
    "Dollar General (store count)": ST + "skip until the scraper is fixed. Frozen for over a year.",
    "Greggs (shop count)": ST + "skip. Scraper breaks and no lead.",
    "Murphy USA (store count)": ST + "skip. Beat the simple forecast in 3 of 11 quarters.",
})

def _ct(folder):
    return f"Company test (studies/{folder}): "


# Company-level tests of the top untested ideas (20 Nov 2026); see studies/COMPANY_TEST_BRIEF.md
TEST_RESULT.update({
    "Airbus": _ct("c_airbus") + "worth building. Price-weighted deliveries beat the simple forecast of commercial aircraft revenue in 23 of 25 quarters (15 of 17 without 2020-23, no-fit version); average miss 5% against 25%. Airbus publishes the deliveries itself, so the edge is in the 20 days before results. Deep test (deep_results.md): the solo signal passed the holdout (6 of the last 8 quarters, miss 393 against 1,301 EUR m) and no combination or model was reliably better; operating profit is promising but has too few quarters.",
    "CEZ": _ct("c_cez") + "worth building for nuclear output in Q1 to Q3: Czech nuclear generation from Energy-Charts beat the simple forecast in 33 of 34 quarters (18 of 18 without 2020-23), average miss 0.1% against 9.5%. Q4 has no lead (CEZ gives full-year output on 1 or 2 January); total generation is only build with caution. Deep test (deep_results.md): for total generation, grid data times CEZ's last-quarter share of each source cut the miss to 0.39 against 0.75 TWh and held on the holdout (5 of 8) but won only 10 of 15 quarters without 2020-23; for EBITDA, free market data did worse than the simple forecast and CEZ's own outlook.",
    "PBF Energy": _ct("c_pbf_energy") + "build with caution. Crack spreads cut the average miss of margin per barrel by about 40% (2.26 against 3.64 dollars) but won only 21 of 39 quarters (11 of 23 without 2020-23); correlation of changes 0.90. Deep test (deep_results.md): seven signal combinations and six model types found no edge; the model chosen before the holdout did worse than the plain crack spread on the last eight quarters (2.93 against 2.26). Pooled refiners test (studies/f_refiners): tanker calls, satellite heat and weekly operations added nothing; one crack-spread model across seven refiners is the forecaster to use, and its forecast is as good 60 days before the release as at the end.",
    "CF Industries": _ct("c_cf_industries") + "build with caution. The world urea price cut the average miss of CF's urea price by about 30% but won only 20 of 36 quarters (9 of 20 without 2020-23); it overshoots in US summer fill seasons.",
    "Galaxy Entertainment Group": _ct("c_galaxy") + "build with caution. Macau market revenue times last quarter's share won 23 of 30 quarters with a much smaller average miss, but only 7 of 14 (gaming) and 9 of 14 (net revenue) without 2020-23, because Galaxy's share moves about 1 point a quarter. Pooled Macau test (studies/f_macau, six operators): nothing improved on this signal. The regulator's VIP and mass split, visitor arrivals by border gate, Wikipedia views and rivals' earlier reports added nothing on the last eight quarters; across all six the signal won 33 of 46 there (miss 5.4 against 9.9 points).",
    "Avis Budget Group": _ct("c_avis") + "build with caution. The car rental price index had a smaller average miss of Americas revenue per day (1.6 against 2.0 points without 2020-23) but won only 25 of 39 quarters (14 of 22 without 2020-23).",
    "EVgo": _ct("c_evgo") + "build with caution. The Station Locator beat the simple forecast of new stalls on average (won 9 of 13) but not reliably, and today's file is a re-dated snapshot that understates past stalls; a check against counts at the time did worse.",
    "Builders FirstSource": _ct("c_builders_firstsource") + "skip. Single-family housing starts lost to the simple forecast of sales growth in every version (at best 12 of 35 quarters), even on core organic growth without acquisitions and lumber.",
    "Far East Hospitality Trust": _ct("c_far_east_hospitality") + "skip. The quarter's last month of official hotel data comes out after the trust reports; the first two months won 14 of 32 normal quarters with a larger average miss.",
    "Cameco": _ct("c_cameco") + "build with caution (re-labelled 21 Nov 2026: beating guidance is no longer required). Cameco's own price-sensitivity table from the previous report forecast the realized price better (miss 2.18 against 2.71 dollars a pound); the free price signal alone won only 16 of 30 quarters.",
})

# One-at-a-time tests (studies/test_queue.csv, studies/TEST_LOG.md)
TEST_RESULT.update({
    "D.R. Horton": _ct("c_dr_horton") + "skip. Of six signal versions, only Redfin pending sales in its states beat the simple forecast of order growth on average, narrowly (miss 11.3 against 12.5 points, t 1.5) and winning 21 of 39 quarters; Zillow and Lennar did worse. Resale and D.R. Horton orders moved in opposite directions in 14 of 48 quarters. Redfin's terms forbid automated downloads.",
    "Landstar System": _ct("c_landstar") + "skip. The truckload price index and Cass shipments track Landstar's revenue per load and loads (growth correlation 0.73 and 0.78) but did not beat the simple forecast without 2020-23 (revenue per load 5.5 against 4.9 points, loads 2.7 against 2.4). The real lead is only 5 to 10 days, and Landstar gave its own quarter-to-date figures early in 11 of 47 quarters. DAT forbids automated access.",
    "Melco Resorts & Entertainment": _ct("c_melco") + "build with caution. Macau market revenue times Melco's share from the quarter before won 24 of 32 quarters without 2020-23 (miss 5.1 against 17.3 points; 37 of 48 overall), but the edge is almost all from 2014-19 (18 of 21); since Q3 2024 it won 4 of 9. Melco's share moves about 0.7 points a quarter, as Galaxy's does. Lead about 35 days; no earlier disclosure in 320 filings. Pooled Macau test (studies/f_macau, six operators): nothing improved on this signal. The regulator's VIP and mass split, visitor arrivals by border gate, Wikipedia views and rivals' earlier reports added nothing on the last eight quarters; across all six the signal won 33 of 46 there (miss 5.4 against 9.9 points).",
    "Murphy USA": _ct("c_murphy_usa") + "build with caution. The store-weighted pump-minus-Gulf-wholesale gap beat 'same as last quarter' for the retail fuel margin in 28 of 41 quarters (miss 3.2 against 5.1 cents; 18 of 25 without 2020-23), but against 'same as a year ago' it wins only narrowly in calm years (14 of 22, 2.7 against 3.0 cents). The wholesale price change alone does not work (correlation -0.13). Lead about 24 days; a June 2025 investor update gave the margin early once.",
    "Okuma": _ct("c_okuma") + "worth building. JMTBA domestic and foreign orders, each times Okuma's share in the latest half-year published before the release, beat 'same growth as last quarter' in 26 of 36 quarters (miss 8.5 against 14.8 points), 18 of 20 without 2020-23 and 9 of 10 in the last ten quarters; it also beat 'same as a year ago' in 28 of 36. Best of five versions, but by a wide margin (p 0.011; under 0.001 without 2020-23). Lead about 20 days, using JMTBA's preliminary figure.",
    "Robert Half": _ct("c_robert_half") + "build with caution (re-labelled 21 Nov 2026: beating guidance is no longer required; against the simple forecast the signal won 8 of the last 10 quarters). Robert Half's own guidance for the quarter, given about 68 days before it ends, missed contract revenue growth by 1.9 points on average from Q2 2021, against 4.1 for BLS temp-help employment and 1.3 against 1.5 in 2024-26; each call also gives the first weeks' growth of the new quarter. Against the simple forecast alone, BLS won 25 of 39 quarters but was a coin toss without 2020-23 (14 of 23).",
    "Sands China": _ct("c_sands_china") + "worth building for total net revenues. Macau market revenue times Sands China's share from the quarter before beat both simple forecasts in 24 and 25 of 31 quarters without 2020-23 (miss 3.8 against 16.7 and 12.8 points; 39 and 40 of 47 overall) and 7 and 6 of the last 9. Its share is the steadiest of the three Macau operators tested relative to its size (0.88 points a quarter, about 3.6%). Casino revenue alone is build with caution. Lead about 21 days; LVS gives no guidance. Pooled Macau test (studies/f_macau, six operators): nothing improved on this signal. The regulator's VIP and mass split, visitor arrivals by border gate, Wikipedia views and rivals' earlier reports added nothing on the last eight quarters; across all six the signal won 33 of 46 there (miss 5.4 against 9.9 points).",
    "Vale": _ct("c_vale") + "skip. Brazil's monthly iron ore export tonnes did not beat the simple forecasts for Vale's sales: best version won 14 and 17 of 31 quarters without 2020-23 (miss 5.4 against 5.5 and 6.2 points) and lost to 'same as a year ago' in the last 9. Vale's sales-to-exports ratio moves 11% a quarter because of stock in transit and at Asian ports. Exports fitted production better (14 of 19 against 'same as a year ago'), but that was the best of 28 versions, so treat it as an idea to retest. Pooled Brazilian exporters test (studies/f_brazil_exporters): same answer; the customs signal lost to the simple forecast again.",
    "ADP (Automatic Data Processing)": _ct("c_adp") + "skip. BLS private payroll growth plus last quarter's gap halved the miss of 'same as last quarter' for US pays per control over 48 quarters (0.51 against 1.02 points) but won only 24 of them; the whole gain is from 2020-23. Without those years it loses (13 of 32, 0.29 against 0.28) and since mid-2024 it won 2 of 9. ADP's own National Employment Report did no better, and its fiscal-year guidance did worse than the simple forecast.",
    "Port of Tauranga": _ct("c_port_of_tauranga") + "skip. IMF PortWatch did not beat the simple forecasts for container volume (TEUs) or tonnes: container tonnes won 2 of 9 halves for TEUs, and its tonnes barely move with TEUs (correlation 0.18) because a quarter of boxes are transhipped. The company's own October update already gives July to September. Stats NZ port cargo weight won 10 of 17 halves for tonnes (6 of 9 without 2020-23), but as the best of 70 versions it is a lead to retest, not a pass.",
    "Sigma Lithium": _ct("c_sigma_lithium") + "promising but too few quarters to trust. Lithium concentrate exports from Minas Gerais through Vitoria beat 'same tonnes as last quarter' in 9 of 12 quarters (miss 11,600 against 15,300 tonnes), but most of the edge is one shutdown quarter (Q4 2025); in the seven normal quarters it won 4 of 7 with a larger miss. Until early 2025 Sigma announced each shipment itself, which beat the customs data; since Q2 2025 the lead is real (median 38 days). The sales-to-exports ratio is very unsteady (38% a quarter). Pooled Brazilian exporters test (studies/f_brazil_exporters): same answer; the customs signal lost to the simple forecast again.",
})

from test_results_round2 import apply_round2  # noqa: E402

apply_round2(TEST_RESULT, NEW_ROWS, _store_row, ST)

# Deep test, Korean exporters (studies/f_korea_exporters), 22 Nov 2026
TEST_RESULT.update({
    "SK hynix": _ct("f_korea_exporters") + "worth building. Korea's chip export value in won times SK hynix's ratio to it last quarter beat 'same growth as last quarter' in 30 of 38 quarters (miss 9.4 against 28.3 points of growth), 19 of 23 without 2020 to 2023 and 7 of the last 8; it called the direction 87% of the time. With only two of the three months public, about 30 days ahead, it still won 7 of the last 8. Caveats: figures are the latest revision, not first prints, and publication dates are taken from calendars. Adding Micron's earlier results helped on the last eight quarters (6.8 against 11.4) but was not better before them.",
    "Samyang Foods": _ct("f_korea_exporters") + "build with caution. Korea's instant-noodle export value times Samyang's ratio to it last quarter beat 'same growth as last quarter' in 10 of 14 quarters (miss 13.4 against 23.4 points of growth), 7 of 11 without 2020 to 2023 and 5 of the last 8 (11.0 against 15.1), calling the direction 79% of the time, 17 days ahead by script. Samyang's share of noodle exports rose from 0.54 to 0.93, so the forecast runs low. Only 19 quarters exist (from 2022). Company figures were read through the owner's Quartr connection; the signal is free.",
    "APR Corp": _ct("f_korea_exporters") + "skip. Korea's cosmetics exports do not see APR: its share of them rose from 1.9% to 14.8% in three years, moving 17% a quarter, and growth in the two moved in opposite directions. The forecast won 2 of 10 quarters (miss 41.4 against 25.4 points of growth). Only 10 quarters could be scored. Company figures were read through the owner's Quartr connection; the signal is free.",
    "Hyundai Motor": _ct("f_korea_exporters") + "not testable by script. The idea uses the 10-day and 20-day export counts, which the customs site does not give to scripts and which have no downloadable history; the full-month product data arrives about two weeks after Hyundai's own monthly sales notice.",
})

# Deep test, Brazilian exporters (studies/f_brazil_exporters), 22 Nov 2026
TEST_RESULT.update({
    "Suzano": _ct("f_brazil_exporters") + "build with caution, and weakly. Brazil's pulp export tonnes times Suzano's ratio to them last quarter was no better than 'same as a year ago' (13 of 30 quarters, miss 11.5 against 11.5 points of growth). A fitted model with all inputs did slightly better (14 of 30, 10.0 against 11.5; 7 of 14 without 2020 to 2023; 4 of the last 8, 12.8 against 13.0). Customs counts cargo when it leaves Brazil and Suzano books the sale weeks later, so the ratio moves 7% a quarter.",
    "Minerva Foods": _ct("f_brazil_exporters") + "build with caution for sales volume: Brazil's beef export tonnes times last quarter's ratio beat 'same as a year ago' in 15 of 22 quarters (miss 14.9 against 18.0 points), 5 of 7 without 2020 to 2023 and 3 of the last 4, and called the direction every time; but the figure tested is the Brazil division's volume (home and export), the ratio moves 13% a quarter and there are few quarters. Export revenue: skip (16.1 against 12.3).",
})

# Deep test, European exporters (studies/f_europe_exporters), 22 Nov 2026
TEST_RESULT.update({
    "ASML": _ct("f_europe_exporters") + "skip. Dutch exports of chip-making machines do not forecast ASML's quarterly system sales: customs times last quarter's ratio won 18 of 47 quarters (miss 41.2 against 27.2 points of growth); the best version, growth of the latest three public months, only matched 'same as a year ago' (23 of 47, 26.7 against 27.2; 4 of the last 8). ASML reports 18 days after the quarter ends, when only about half the quarter's customs data is public, and it books a machine when the customer accepts it, not when it ships; the ratio moves 15% a quarter.",
    "Ferrari": _ct("f_europe_exporters") + "skip. Italian exports of large-engine cars lost clearly to 'same as a year ago' (8 of 25 quarters, miss 12.3 against 10.5 points; 1 of the last 8, 13.4 against 2.3). Ferrari's shipments are planned and barely move, the customs codes cover other makers, and only two of three months are public before results. Tested from 2020 only.",
    "Mowi": _ct("f_europe_exporters") + "build with caution. Norway's weekly salmon export tonnes times a four-quarter average ratio beat the simple forecast in 17 of 30 quarters (miss 9.8 against 11.9 points of growth), 11 of 14 without 2020 to 2023 and 7 of the last 8 (6.9 against 12.9), and called all 10 of the biggest moves. But it lost in 2020 to 2023 (6 of 16), and four of the last eight quarters are flattered by the Nova Sea acquisition; without them it won 13 of 26. The signal is complete about 17 days before Mowi's trading update. Company figures were read through the owner's Quartr connection; the signal is free.",
    "Novo Nordisk": _ct("f_europe_exporters") + "not testable. Denmark keeps its insulin and hormone-medicine export lines, and most destinations for medicines, confidential. The series that is visible had no link to US sales (4 of 24 quarters, miss 19.8 against 8.7 points).",
    "Remy Cointreau": _ct("f_europe_exporters") + "build with caution. Two months of French cognac export value times a four-quarter average ratio beat 'same as a year ago' in 14 of 21 quarters (miss 11.2 against 19.4 points of growth), 8 of 11 without 2020 to 2023 and 5 of the last 8 (9.6 against 13.6), a median 11 days before the sales release. Against 'same growth as last quarter' it won only 3 of the last 8. Remy is about 23% of French cognac exports and that share moves 22% a quarter, mostly with the seasons. History starts in 2020. Company figures were read through the owner's Quartr connection; the signal is free.",
})

# Deep test, car registrations (studies/f_car_registrations), 22 Nov 2026
TEST_RESULT.update({
    "Volkswagen Group": _ct("f_car_registrations") + "worth building. Europe-wide registrations of the group's brands (ACEA) times last quarter's ratio beat the simple forecast in 19 of 25 quarters (miss 6.7 against 13.9 points of growth), 9 of 11 without 2020 to 2023 (2.6 against 3.7) and 7 of the last 8 (1.0 against 3.4), calling the direction 92% of the time and all 9 of the biggest moves, about three weeks before Volkswagen's release using the first two months of the quarter. The ratio moves under 2% a quarter. Caveats: only 11 quarters fall outside 2020 to 2023; 12 quarters of Western Europe deliveries were read from Volkswagen's interim reports through the owner's Quartr connection, with estimated release dates, and ten of them run about 0.75% above the press-release definition.",
    "Tesla": _ct("f_car_registrations") + "skip. European registrations cover about 18% of Tesla's deliveries and arrive mostly in the quarter's last month (April and May 2022: about 1,470 each; June: 23,223), so a part-quarter count misleads. The named forecaster won 2 of 14 quarters; the plain one won 4 of the last 8 (miss 17.3 against 16.4 points) and 'same as a year ago' beat both (10.6). Chinese weekly insurance figures were not tested (hand collection).",
    "Polestar": _ct("f_car_registrations") + "not testable yet. Only 8 quarters exist on Polestar's restated sales definition with a year-ago figure, and German registrations cover 7% of its sales, under the 15% floor. Needs Dutch, Swedish and Norwegian counts and more history.",
    "BMW Group": _ct("f_car_registrations") + "skip. German battery-electric registrations of BMW and MINI cover only about 17% of BMW's worldwide battery-electric deliveries, and that share swings 15% a quarter. The forecast lost to the simple one in 13 of 19 quarters (miss 30.0 against 21.0 points of growth) and in 5 of the last 8. Company figures were read through the owner's Quartr connection; the signal is free.",
    "Renault Group": _ct("f_car_registrations") + "promising but too few quarters to trust. Europe-wide registrations of the group's brands cover 56% of Renault's worldwide sales and track steadily (the ratio moves 2.8% a quarter). The forecast won 9 of 15 quarters (miss 5.5 against 6.1 points of growth), 7 of 11 without 2020 to 2023 and 6 of the last 8 (4.3 against 6.9), a median 28 days ahead. But only 15 quarters are comparable since Renault left Russia, it lost before the last eight quarters (3 of 7), and 'same as a year ago' beat it on them (4.0). Whether Renault posts its own monthly sales first is unverified. Company figures were read through the owner's Quartr connection; the signal is free.",
    "NIO": _ct("f_car_registrations") + "not testable by script. The weekly Chinese insurance registrations are reported only in news articles whose site bars scripts; the owner would need to type in about 200 weeks, or start saving them weekly.",
})

# Deep tests, federal contractors (studies/f_federal_contracts) and airports (studies/f_airports), 22 Nov 2026
TEST_RESULT.update({
    "Maximus": _ct("f_federal_contracts") + "skip. Federal money committed to Maximus is 85% of its federal segment's revenue over a year, but quarter by quarter the two do not move together (correlation -0.14): money is committed in lumps and billed over the following year or more. The commitments forecast won 6 of 26 quarters (miss 22.4 against 5.9 points of growth) and 2 of the last 8.",
    "GEO Group": _ct("f_federal_contracts") + "skip. Only 38% of GEO's revenue appears as federal commitments under its name (many centres are contracted through local governments), and the two do not move together (correlation -0.03). The forecast won 3 of 38 quarters (miss 21.0 against 3.0 points of growth).",
    "Aena": _ct("f_airports") + "skip. Flights at Aena's Spanish airports times last month's passengers per flight lost to the simple forecast (25 of 63 months outside 2020 to 2023, miss 2.46 against 2.08 points of growth; 5 of the last 12). The free official flight file is also published monthly, about 16 days after month end, after Aena's own release. A seasonal version did much better (46 of 63; 7 of the last 12) but was not the named forecaster; it needs a self-collected daily count and six more months to count.",
    "Athens International Airport": _ct("f_airports") + "build with caution, weakly. Flights at Athens times last month's passengers per flight edged the simple forecast (31 of 67 months outside 2020 to 2023, miss 2.83 against 3.01 points of growth; 5 of the last 12, 2.61 against 2.80). The free official flight file arrives about 16 days after month end and Athens reports on day 6, so a script has no lead; a lead needs a daily count collected from an open aircraft tracker. A seasonal version did much better (42 of 67; 10 of the last 12) but was not the named forecaster.",
})

# Deep tests, single companies (studies/c_boeing, c_rio_tinto, c_cheniere), 22 Nov 2026, each reviewed by three independent reviewers
TEST_RESULT.update({
    "Boeing": _ct("c_boeing") + "worth building. Deliveries by model, weighted by list price, times a four-quarter average of revenue per weighted delivery beat the simple forecast in 39 of 47 quarters, 26 of 31 without 2020 to 2023, and on the last eight won 8 of 8 against 'same as a year ago' and 7 of 8 against the harder 'same as last quarter' (miss $190m against $1,882m). Expect a miss of about $200m to $400m, 2 to 4% of revenue. The deliveries release comes a median 15 days before earnings (minimum 3: Boeing pre-announced revenue in the two 2024 strike quarters). Three independent reviewers confirmed it: no use of future data, price weights checked, result unchanged when the weights are varied by 20 to 30%. Any analyst can compute this, so it shows closeness to the reported figure, not an advantage over the market.",
    "Rio Tinto": _ct("c_rio_tinto") + "build with caution. Dry-bulk tonnes leaving Dampier and Port Walcott (IMF PortWatch) times a four-quarter average ratio forecast Pilbara shipments within about 1.2 million tonnes on about 82 (simple forecast 3.2), winning 20 of 27 quarters and all 9 big moves, but only 6 of 11 from 2024 on and 5 of the last 8. In calm recent quarters it was worse than 'same as a year ago' (2 of 7); the gain comes from the few large moves. The forecast has run low on the last eight quarters, and the newest (Q3 2026) is its largest miss: ship calls at Dampier look undercounted. Only today's revised ship data exists, so real-time accuracy is unproven. Lead 3 to 10 days.",
    "Cheniere Energy": _ct("c_cheniere") + "build with caution. The US Department of Energy's list of LNG cargoes by terminal, for the months public before results, forecast Cheniere's exported volume in 22 of 35 quarters (miss 6.3 against 10.8 points of growth), 13 of 19 without 2020 to 2023 and 5 of the last 8 (2.3 against 5.7), and is usable about 30 days ahead. The ratio is very steady (0.5% a quarter). But the gain is in quarters when new production units were starting up, which is public knowledge; in the 8 quarters with no new unit 'same as a year ago' was closer (2.4 against 3.6). Most publication dates of the government file are assumed by rule.",
})

# Independent review of the earlier passes, 22 Nov 2026 (22 reviewers; see studies/REVIEW_OF_PASSES.md).
# These lines replace the earlier text for the row. Applied last in build_ideas.py.
_SC = "Store-count test (studies/store_counts): "
_RV = " (verdict after independent review, 22 Nov 2026)"
REVIEWED = {
    "Airbus": _ct("c_airbus") + "worth building" + _RV + ". Price-weighted deliveries forecast commercial aircraft revenue: against the harder simple forecast, 'same as a year ago', the signal won 22 of 25 quarters (miss EUR 584m against 1,839m) and 6 of the last 8 (393 against 1,301), 16 to 20 days before results. Three reviewers could not break it; every input was public 19 to 42 days before results. The no-fit version named in the deep test won 5 of the last 8, the minimum. The earlier text's 23 of 25 was against the easier simple forecast.",
    "SK hynix": _ct("f_korea_exporters") + "worth building" + _RV + ". Korea's chip export value in won times SK hynix's ratio to it last quarter beat 'same growth as last quarter' in 30 of 38 quarters (miss 9.4 against 28.3 points of growth), 19 of 23 without 2020 to 2023 and 7 of the last 8. Three reviewers could not break it: it also beat the hardest simple forecast found, 'same quarter-on-quarter change' (33 of 38; 8 of the last 8, 11.4 against 33.4), and held with only two months public and with the Bank of Korea index alone. Cautions: 11 of the last 12 misses are on the low side (the ratio keeps rising), export figures are revised values, and publication dates are taken from calendars.",
    "Volkswagen Group": _ct("f_car_registrations") + "promising but too few quarters to trust" + _RV + ". Europe-wide registrations of the group's brands times last quarter's ratio beat the simple forecast in 19 of 25 quarters (miss 6.7 against 13.9 points of growth) and 7 of the last 8 (1.0 against 3.4), about three weeks ahead. Two of three reviewers kept it at worth building, but the rule needs 12 quarters outside 2020 to 2023 and there are 11, all from 2024 on, 8 of them the last eight, which were scored twice (once before 12 quarters were added). One more quarter, due January 2027, would settle it. Twelve quarters came from interim reports through the owner's Quartr connection, with estimated release dates.",
    "Sands China": _ct("c_sands_china") + "build with caution" + _RV + ". Macau market revenue times Sands China's share last quarter beat the two simple forecasts first tested in 24 and 25 of 31 quarters without 2020 to 2023. But the harder one was never tested: against 'same revenue as last quarter' it won 18 of 31 (miss 3.8 against 5.3 points), 7 of 15 from 2019 on and 4 of the last 8. Its edge over 'same as a year ago' was 15 of 16 in 2015 to 2018 and 10 of 15 since. The average miss is smaller on every cut; the win rate is not reliable. No use of future data was found.",
    "Okuma": _ct("c_okuma") + "build with caution" + _RV + ". Industry machine-tool orders, split home and export, times Okuma's share beat 'same growth as last quarter' in 26 of 36 quarters. Against the harder 'same as last quarter', never tested before, it won 24 of 36 (67%, miss 8.5 against 11.0 points), 14 of 20 without 2020 to 2023 and 7 of the last 8. The split version was chosen from six on the same quarters it was scored on. Also unverified: a trade newspaper publishes Okuma's own monthly orders at about the same time as the industry figures, which would remove the lead.",
    "CEZ": _ct("c_cez") + "build with caution for total generation; no lead for nuclear output" + _RV + ". The earlier pass was for nuclear output (33 of 34 quarters). Reviewers found that CEZ's own power-plant bulletins give year-to-date nuclear output every working day: the 1 October 2026 bulletins sum to 23.2956 TWh, exactly the nine-month figure CEZ reported on 12 November. So the company publishes that figure itself the morning the signal completes. For total generation the no-fit forecast won 19 of 27 quarters (miss 0.39 against 0.75 TWh) and 5 of the last 8, but 10 of 15 without 2020 to 2023; the real unknown is the 40% that is not nuclear.",
    "Bloomin' Brands (Outback restaurant count)": _SC + "worth building" + _RV + ". Beat 'same openings as last quarter' in 14 of 17 quarters, 'same quarter a year ago' in 13 of 14 and 'no change' in 15 of 17 (miss 0.8 restaurants against 4.2); 7 of the last 8; no quarters were filtered out; known 35 days or more before results. The typical change is only 2 restaurants, and whether the company announced its large closure quarters beforehand was not checked.",
    "Fastned (station count)": _SC + "worth building" + _RV + ". Beat 'same openings as last quarter' in 12 of 13 quarters, a four-quarter average in 11 of 13 and 'same quarter a year ago' in 9 of 13 (miss 1.5 stations against 4.8 and 4.2); 7 of the last 8; no quarters were filtered out. Recent misses are growing (2, 7 and 6 stations in the last three quarters) and the lead is 7 to 16 days.",
    "B&M European Value Retail (store count)": _SC + "worth building" + _RV + ". Beat 'same openings as last quarter' in 13 of 16 quarters and both harder simple forecasts in 10 of 13 (miss 2.3 stores against 7.8 and 5.6); 7 of the last 8; unchanged with no filter. The typical change is 5 stores and the lead is as short as 7 days before some trading updates.",
    "Ross Stores (store count)": _SC + "build with caution" + _RV + ". The count is accurate (14 of 14; 12 of 14 against 'same quarter a year ago', miss 0.9 against 4.4), but Ross announces each batch of store openings by press release before the quarter ends, so for the first three quarters the company gives the figure itself. The store finder may lead those releases by a few weeks; that was not tested. The earlier '0.9 against 20.9' was against the easier simple forecast.",
    "Burlington Stores (store count)": _SC + "promising but too few quarters to trust" + _RV + ". The recorded 10 of 10 left out the latest quarter, where the scraper broke (592 stores listed against 1,287 reported); the filter that removed it used the reported figure of that same quarter. On all quarters it is 10 of 11 with a larger average miss (64.5 against 25.5). Only 10 quarters, and the scraper was still broken at the end of October 2026.",
    "Dollarama (store count)": _SC + "build with caution" + _RV + ". The recorded 9 of 11 was against 'same openings as last quarter' only; against 'same quarter a year ago' it won 5 of 11 and against a four-quarter average 7 of 11 (miss 4.5 against 7.2 and 6.1). Three quarters when the scraper was broken were removed using the reported figures; with them it is 9 of 14 with a far larger miss.",
    "Accor (hotel count)": _SC + "build with caution, close to skip" + _RV + ". Against a four-quarter average of reported openings the hotel count won 9 of 14 with a larger average miss (25.8 against 22.5), and on the last eight quarters it missed by more than 'same quarter a year ago' (31.8 against 25.0). Week-to-week noise in the scraped count exceeds a typical quarter's change of about 40 hotels.",
    "McDonald's Holdings Japan (restaurant count)": _SC + "build with caution" + _RV + ". The count is accurate (12 of 15; 8 of 12 against 'same quarter a year ago', miss 3.3 against 6.0), but the lead is about one week, not 40 days: the company publishes its restaurant count monthly, about 9 days after month end, and two of each quarter's three months are public before the quarter ends.",
    "Sweetgreen (restaurant count)": _SC + "build with caution" + _RV + ". The recorded 8 of 10 rests on a scraper that listed about 82% of restaurants and on a filter that removed the latest quarter with hindsight; on all quarters it is 8 of 11 with a larger average miss (8.4 against 5.8), and 6 of 10 against 'same quarter a year ago'. The scraper changed scope in August 2026, so the current series has one quarter of history.",
    "Shake Shack": _SC + "build with caution" + _RV + ". The recorded 11 of 12 left out two quarters where the store finder failed, using the reported figures to decide; with them it is 11 of 14 and the average miss is barely better (8.9 against 10.9), and against a four-quarter average it won 6 of 10. The scraper has been broken since mid-October 2026 (about 435 listed against 738 reported).",
}

# Deep test, Steam player counts (studies/f_steam_players), 22 Nov 2026; verdicts after three independent reviews
_SP = _ct("f_steam_players")
TEST_RESULT.update({
    "Paradox Interactive": _SP + "build with caution, weakly (verdict after independent review). Peak players on Steam across 28 games times the four-quarter average revenue per player beat the hardest simple forecast on average over all quarters (30 of 42, miss 16.0% against 21.9%) and outside 2020 to 2023 (14 of 26, 16.2% against 19.6%), about four weeks before results. But there is no edge since 2024: 5 of 11 with a larger miss (15.1% against 14.7% for 'same quarter a year ago'), 4 of the last 8, and reviewers found that the average of the same quarter in the last two years, which the test left out, missed by 8.7% since 2024. Nine of the last eleven forecasts were too high. A fitted version using player surges looked better on the last 8 (7.5% against 11.2%) but was added after the tester had seen recent quarters; re-score after four more quarters.",
    "CD Projekt": _SP + "build with caution (verdict after independent review). Peak players on Steam for six games times the four-quarter average revenue per player beat the hardest simple forecast in 6 of the last 8 quarters (miss 17.5% against 21.7%) and 8 of 10 since 2024, about eight weeks before results and with every release date exact. But the win rate overall is 62%, and before the last eight quarters it lost outside 2020 to 2023 (4 of 13, 31.0% against 22.2%), so the record turns from losing to winning at the holdout; re-score after four more quarters. Only two of the six nearby versions won on the last eight (misses 17 to 28%). Console sales, subscription-service payments and licensing are invisible to Steam, and 71% of forecasts were too high.",
    "11 bit studios": _SP + "build with caution, close to skip (verdict after independent review). Peak players on Steam times the four-quarter average revenue per player beat the hardest simple forecast on average (26 of 41, miss 28.6% against 38.2%; 16 of 25 outside 2020 to 2023), but the edge is from before 2020 (11 of 15). Since 2024 it won 5 of 10 (33.7% against 36.9%) and 4 of the last 8, with misses from 67% low to 88% high, and the two-year seasonal average left out of the test did better (31.2%). Subscription-service licence payments and deferred revenue dominate some quarters. The lead is 29 days or more, not the 44 first stated, because first-quarter forecasts need the fourth-quarter figure.",
    "Pearl Abyss": _SP + "skip. Black Desert revenue is steady (it moves about 11% a quarter) and Steam players lost to the four-quarter average on every view: 13 of 28 (miss 13.5% against 10.8%), 8 of 14 outside 2020 to 2023 and 4 of the last 8 (17.1% against 10.7%). No other version did better. Black Desert earns from in-game spending on several platforms and its own launcher. Crimson Desert, a paid game where Steam is close to half of sales, has three reported quarters: too few to test.",
    "Krafton": _SP + "promising but too few quarters to trust (verdict after independent review). Only 11 quarters fall outside 2020 to 2023 and the rule needs 12; 8 of 23 reported values are unverified. The forecaster named in advance (average PUBG players times last quarter's revenue per player) lost: 10 of 18, miss 26.1% against 24.3%, and 3 of the last 8. Versions using the ratio from a year earlier did better (13 of 18, 17.8% against 24.3%; 5 of the last 8) but were picked after the fact and cannot count. Re-test with that version named in advance once more quarters exist.",
    "Ubisoft": _SP + "skip. Steam sees too little of Ubisoft: most PC play is on its own launcher and it released nothing new on Steam from 2019 to late 2022. Peak players across 31 games lost clearly to 'same quarter a year ago' for PC net bookings: 17 of 40 (miss 47.8% against 35.6%), 10 of 24 outside 2020 to 2023 and 4 of the last 8. The company's own quarterly target misses by 13%; it also pre-announced the figure in 4 of the last 16 quarters.",
})

# Steam store review counts added to the same study (studies/f_steam_players/review_results.md), 23 Nov 2026,
# after three independent reviews. Appended to the player-count text; no verdict changes.
for _k, _v in {
    "Paradox Interactive": " Review counts from the Steam store, tested 23 Nov 2026, did worse than players: 2 of the last 8 (miss 45.7% against 11.2%), because waves of negative reviews unrelated to sales inflate the count.",
    "CD Projekt": " Review counts from the Steam store, tested 23 Nov 2026, gave the same record as players (5 of the last 8, 17.7% against 21.7%; 3 of 10 before those quarters) and add nothing.",
    "11 bit studios": " Review counts from the Steam store, tested 23 Nov 2026, did better here than players since 2024: 27 of 38 (miss 27.8% against 39.5%), 16 of 22 outside 2020 to 2023 and 5 of the last 8 (21.5% against 35.3%). That meets the bars by exactly one quarter each, on eight quarters already used for the player test, and two wins are launch quarters the forecast under-called by half; held at caution until four fresh quarters are scored.",
    "Pearl Abyss": " Review counts from the Steam store, tested 23 Nov 2026, do not follow Black Desert revenue at all (2 of the last 8, 19.6% against 7.8%).",
    "Krafton": " Review counts from the Steam store, tested 23 Nov 2026, were level with the simple forecast (8 of 15, 23.1% against 25.1%; 3 of the last 8 with a larger miss); PUBG is free to play, so its reviews are not purchases.",
    "Ubisoft": " Review counts from the Steam store, tested 23 Nov 2026, also lost on every view (last 8: 5 of 8 but a larger miss, 30.3% against 29.2%).",
}.items():
    assert "f_steam_players" in TEST_RESULT[_k]
    TEST_RESULT[_k] += _v

# Deep test, airline flight counts (studies/f_airlines and studies/f_airlines_us), 23 Nov 2026; verdicts after three independent reviews
_AE = _ct("f_airlines")
_AU = _ct("f_airlines_us")
TEST_RESULT.update({
    "Ryanair": _AE + "build with caution (first recorded as worth building; lowered on independent review). Eurocontrol's free daily file of flights by airline group, times guests a year ago and the recent drift in guests per flight, beat the hardest simple forecast of monthly guests in 26 of 29 months (miss 0.54% against 2.28%), 16 of 17 before the last twelve months and 10 of 12 in them (0.31% against 1.36%). Held at caution because the lead is short and assumed, not measured: Ryanair reports 2 to 5 days after month end and the file is public the next morning, which leaves about one day in a third of months, and weekend updates of the file are unverified. The history is only 29 months with no strike or shutdown in it, the win record does not survive a 1% error in the flight counts, and the miss is about the size of the rounding in the reported figure. Whole-airport counts at its main bases failed (28 of 66). After 20 days of a month the forecast already won 21 of 29 (1.39% against 2.28%).",
    "Wizz Air": _AE + "build with caution (seats first recorded as worth building; lowered on independent review). Eurocontrol's daily count of Wizz Air Group flights times last month's seats per flight beat the hardest simple forecast of monthly seats in 30 of 34 months (miss 0.47% against 3.18%) and 11 of the last 12 (0.35% against 3.46%); for passengers it won 20 of 29 (1.37% against 3.28%), one month short of the 70% bar, because how full the planes are moves. Held at caution because Wizz reports 2 to 4 days after month end, so the lead is one day in about half the months and rests on unverified weekend updates of the file; seats are capacity the airline sets itself; and its past figures were read from Investegate's copy of its stock-exchange notices, whose terms allow personal reference only and do not mention scripts (the owner has not yet ruled on that source).",
    "easyJet": _AE + "promising but too few quarters to trust (first recorded as build with caution; lowered on independent review). Eurocontrol's daily count of easyJet Group flights forecast quarterly seats flown within 0.7% (7 of 8 quarters against the simple forecast's 2.7%) about 23 days before the statement, and passengers within 1.4% (6 of 8). But only 8 quarters could be scored, none before the holdout, and the monthly rows come three to a statement. Against easyJet's own seat guidance, which the test had not scored, the count won only 5 of 8 quarters (0.67% against 0.92%). Re-score when 12 quarters are on file.",
    "Deutsche Lufthansa": _AE + "promising but too few quarters to trust (verdict confirmed on independent review). Eurocontrol's daily count for the five group airlines forecast quarterly group flights in 5 of 6 quarters (miss 0.55% against 2.37%), about 30 days before results; flights at the five hub airports missed three times as much. Passengers did worse than the simple forecast (1 of 6, 3.17% against 2.54%) because planes got fuller. Only 11 quarters of Lufthansa's figures could be read by script: earlier reports sit on its investor site, whose robots file disallows AI agents, so no request was made.",
    "Southwest Airlines": _AU + "build with caution (verdict confirmed on independent review). The US transport statistics office's on-time file counts Southwest's flights almost exactly: the whole quarter's count gives trips flown within 0.14 points of growth, against 2.18 for the simple forecast. But the file is posted once a month, 30 to 104 days after month end, so only one or two months of a quarter are public before results. From that part the forecast won 11 of 15 quarters outside 2020 to 2023 (0.94 against 2.18 points), exactly the 70% bar and by one quarter won by 0.08 points; with a lead of three days or more it is 10 of 15, with the first month only 8 of 15, and the last three quarters were lost. On the last eight quarters it won 5 of 8 against the simple forecast fixed in advance (1.05 against 2.47). A self-collected daily count would give the whole quarter about 24 days early, but no free one with history exists by script. The other half of the idea, revenue per seat mile from the fares index, was not tested.",
})

# Eurocontrol's daily files tested again (studies/f_eurocontrol), 16 Dec 2026, with the last days of each period left out; verdicts after three independent reviews.
# These replace the earlier texts for the same rows.
_EC = _ct("f_eurocontrol")
TEST_RESULT.update({
    "Ryanair": _EC + "worth building. Eurocontrol's free daily file of flights by airline group, times guests a year ago and the recent drift in guests per flight, forecasts monthly guests. With the last three days of the month left out it beat the hardest simple forecast in 29 of 35 months from 2024 on (miss 0.58% against 2.14%), 10 of the last 12, and 70 of 79 since 2020. A week before the release it still won 28 of 35, or 26 of 35 if the file runs three days behind. Raised from caution: the file does update at weekends and holidays, its history goes back to 2020, not 2023, and by the owner's rule of 16 December 2026 a gap of one to three days does not count against a source. Three independent reviewers confirmed it. Limits: the last 12 months had been scored once before; the record does not survive a random 1% error in the counts (none was found); and for November 2026 'same as a year ago' was closer (13.8 million exactly, against our 13.87).",
    "Wizz Air": _EC + "worth building for seats only; for passengers, build with caution. Eurocontrol's daily count of Wizz Air Group flights times last month's seats per flight, with the last three days of the month left out, beat the hardest simple forecast of monthly seats in 30 of 35 months from 2024 on (miss 0.63% against 3.17%), 11 of the last 12, and 82 of 82 since 2020. A week before the release it still won 30 of 35. Passengers won 26 of 35 (1.46% against 3.29%) but 57 of 82 since 2020, just under the 70% bar, and lost in 2022 and 2023, because how full the planes are moves: November 2026 passengers came in 5.4% below the count's forecast. Raised from caution for seats on the same grounds as Ryanair; three independent reviewers confirmed it. Seats are capacity the airline sets itself. Past figures were read from its stock-exchange notices on Investegate, which the owner allowed for this company.",
    "easyJet": _EC + "promising but too few quarters to trust. Eurocontrol's daily count of easyJet Group flights, with the last three days left out, forecast quarterly seats in 10 of 11 quarters from 2024 on (miss 0.42% against 2.20%) and all 15 since 2022, about three weeks before the statement; passengers 9 of 11 (0.98% against 2.72%). The rule needs 12 quarters outside 2020 to 2023, so the quarter to December 2026 decides it. easyJet's own seat guidance was nearly as good (the count won 5 of 8 quarters in the November test).",
    "Aena": _EC + "build with caution (raised from skip). The daily airport file covers Madrid, Barcelona, Malaga and Palma. Their flight growth times last year's passengers and the recent trend in passengers per flight forecast Aena's Spanish passengers in 42 of 63 months outside 2020 to 2023 (miss 1.10% against 1.69%) and 8 of the last 12, with the whole month public about 12 days before the release. The win rate is under the 70% bar. The earlier test failed on a different formula (last month's passengers per flight) and wrongly recorded that no daily count could be read by script.",
    "Athens International Airport": _EC + "build with caution. The daily airport file gives the whole month about five days before Athens reports. Flight growth times last year's passengers and the recent trend in passengers per flight won 45 of 67 months outside 2020 to 2023 (miss 1.83% against 2.55%), 25 of 34 from 2024 on and 10 of the last 12; with the last three days left out 42 of 67 and 8 of the last 12. The win rate outside 2020 to 2023 is 67%, under the 70% bar. The earlier test wrongly recorded that a script has no lead.",
    "Fraport": _EC + "build with caution. Frankfurt's flights from the daily airport file, with last year's passengers and the recent trend in passengers per flight, forecast its monthly passengers in 38 of 59 months outside 2020 to 2023 (miss 1.52% against 2.36%) and 9 of the last 12 (1.36% against 3.04%), with the whole month public about 12 days before the release. The win rate is 64%, under the 70% bar. Passengers at Frankfurt only; movements were not scored because the count nearly equals them.",
    "Flughafen Wien": _EC + "build with caution. Vienna's flights from the daily airport file, with last year's passengers and the recent trend in passengers per flight, forecast its monthly passengers in 41 of 66 months outside 2020 to 2023 (miss 2.10% against 2.74%) and 10 of the last 12 (1.25% against 2.54%), with the whole month public about two weeks before the release. The win rate is 62%, under the 70% bar.",
})
OVERRIDES.update({
    "Ryanair": {"the signal in one sentence": "Eurocontrol's free daily count of Ryanair Group flights, added up through the month and compared with the same month a year earlier.",
                "main pitfall": "The company reports within about two days of month end, so the last one to three days must be estimated. Fuller planes do not show up in a flight count.",
                "days of lead": "About 2 for the whole month; the forecast still worked 7 days before the release"},
    "Wizz Air": {"reported figure forecast": "Monthly seats flown (8.36 million in October 2026)",
                 "the signal in one sentence": "Eurocontrol's free daily count of Wizz Air Group flights times last month's seats per flight.",
                 "how the signal maps to the figure": "Wizz flies one aircraft family, so seats per flight barely move from month to month; flights times last month's seats per flight gives seats. Passengers depend on how full the planes are and are forecast less well.",
                 "main pitfall": "The company reports one to four days after month end, so the last days must be estimated. Seats are not passengers: the share of seats filled can move by several points.",
                 "days of lead": "About 2 for the whole month; the forecast still worked 7 days before the release"},
    "Flughafen Wien": {"days of lead": "About 12 to 14 from Eurocontrol's daily airport file",
                       "main pitfall": "Flights, not passengers: low-cost airlines leaving Vienna in 2026 cut passengers by more than flights."},
    "Aena": {"main pitfall": "Bigger or fuller planes do not show up in a flight count, and the daily file covers four of the Spanish airports."},
    "Athens International Airport": {"main pitfall": "The airport publishes within a week, so the lead is about five days. Search interest is a relative index that shifts between downloads and has no proven link to passengers."},
})

# More European airlines on Eurocontrol's daily file (studies/f_airlines_more), 17 Dec 2026; verdicts after three independent reviews.
# All three new rows are kept, including the two that failed, so that the list does not show only what worked.
_AM = _ct("f_airlines_more")
def _airline_row(company, ticker, figure, own, lead, share, months, pitfall, scores, link):
    return R("Airlines", company, ticker, figure,
             f"Eurocontrol's free daily count of {company}'s flights, added up through the month and compared with the same month a year earlier.",
             "Eurocontrol performance data",
             "Passengers a year ago, times the growth in flights, times the recent drift in passengers per flight (average of the last three reported months).",
             own, lead, share, "Daily flights by airline group; see the notes in studies/f_airlines_more/results.md", months, "Daily", pitfall,
             "Eurocontrol's notice allows copying in whole or part if its notice is kept, and no modifying without permission.", scores, link)
NEW_ROWS += [
    _airline_row("Icelandair", "ICEAIR, Nasdaq Iceland", "Monthly passengers (332,964 in November 2026)", "Monthly traffic release 6 to 8 days after month end.",
                 "About 5 to 7 for the whole month", "Over 75%: passenger revenue was 84% of income in the first nine months of 2026", "20 months (flight counts start in January 2024)",
                 "Passengers and revenue can move in opposite directions: in July to September 2026 passengers fell about 3% and passenger revenue rose 11%. The count includes domestic flights and possibly some cargo and charter flights.",
                 (2, 4, 3, 4, 4), "https://mfn.se/a/icelandair-group ; see studies/f_airlines_more/reported.csv for the release behind each month"),
    _airline_row("Finnair", "FIA1S, Nasdaq Helsinki", "Monthly passengers (987,100 in November 2026)", "Monthly traffic release 5 to 9 days after month end.",
                 "About 4 to 7 for the whole month", "Share of revenue from passengers unverified", "79 months (35 outside 2020 to 2023)",
                 "How full the planes are, and the mix of short and long flights, move more than the flight count does.",
                 (2, 4, 5, 4, 4), "https://news.cision.com/finnair ; see studies/f_airlines_more/reported.csv for the release behind each month"),
    _airline_row("Norwegian", "NAS, Oslo Bors", "Monthly passengers of Norwegian, without Wideroe (1,577,553 in November 2026)", "Monthly traffic release 4 to 9 days after month end, usually 5 or 6.",
                 "About 4 or 5 for the whole month", "Share of revenue from passengers unverified", "73 months (33 outside 2020 to 2023)",
                 "How full the planes are moves more than the flight count does.",
                 (2, 4, 5, 4, 4), "https://media.uk.norwegian.com/ ; see studies/f_airlines_more/reported.csv for the release behind each month"),
]
TEST_RESULT.update({
    "Icelandair": _AM + "build with caution. Eurocontrol's daily flight count, times passengers a year ago and the recent drift in passengers per flight, beat the hardest simple forecast of monthly passengers in 15 of 20 months the day before the release (miss 1.58% against 4.34%), and in 16 of 20 with the last three days left out (1.95%); 8 of the last 12 either way. It meets every bar, but only just: one more loss in the last twelve would fail it, only 20 months exist, the other two formulas fail, and since June 2026 it has won only 3 of 6 with a slightly larger miss than the simple forecast (2.78% against 2.62%). Three independent reviews reproduced it, found no use of future data, and found the link with flights real.",
    "Finnair": _AM + "skip. Flight counts do not beat the simple forecast of monthly passengers: 17 of 35 months outside 2020 to 2023, miss 3.02% against 2.98% (3.14% against 3.08% after allowing for Finnair's own correction of its 2024 figures). The higher total, 51 of 79, comes from the crisis years.",
    "Norwegian": _AM + "skip. Flight counts do not beat 'same growth as last month' for monthly passengers: 13 of 33 months outside 2020 to 2023, miss 2.65% against 2.71%, and 5 of the last 11. Two months of reports could not be read; they cannot change the verdict.",
    "TUI": _AM + "promising but too few quarters to trust, and the edge is small. Growth in TUI Group's flights times customers a year ago missed quarterly tour-operator customers by 2.57% on average, against 3.43% for the hardest simple forecast, but won only 7 of 11 quarters against it and 6 of 11 against average growth over four quarters. The rule needs 12 quarters outside 2020 to 2023. The formula was not fixed in advance (the one fixed for the other airlines missed by 2.94%), five of the eleven figures are worked out from rounded numbers, and Eurocontrol regrouped TUI's airlines during 2026.",
    "Jet2": _AM + "not testable yet. Jet2 reports flown passengers for half years only, and Eurocontrol's count of its flights starts in January 2023, so there are three year-on-year comparisons: flights up 13%, 7% and 6%, passengers up 11%, 6% and 9%. The passenger figures come from search results and are unverified.",
})
OVERRIDES.update({
    "TUI": {"reported figure forecast": "Quarterly tour-operator customers (5.49 million in April to June 2026)",
            "the signal in one sentence": "Eurocontrol's free daily count of TUI Group flights, compared with a year earlier inside the same file.",
            "main pitfall": "TUI also buys seats on other airlines, and a growing share of its customers book flexible packages that may use them. Eurocontrol changed which airlines count as TUI during 2026."},
})

# Verbund on Energy-Charts' Austrian hydropower output (studies/c_verbund), 18 Dec 2026; verdict after three independent reviews.
TEST_RESULT.update({
    "Verbund": _ct("c_verbund") + "build with caution. Austria's hydropower output from Energy-Charts, times Verbund's output a year earlier and the recent drift between the two, missed Verbund's quarterly hydropower generation by 4.9% on average against 12.4% for the hardest of nine simple forecasts, winning 31 of 40 quarters and 6 of the last 8, with the whole quarter known 36 to 79 days before results. Held at caution: outside 2020 to 2023 it won 18 of 24 against the hardest but 16 of 24 against 'average of the last four quarters', and before the 2025-26 drought only 10 of 17; most of the margin comes from very dry or wet quarters. Verbund publishes no hydro figure before results. Energy-Charts' history is today's revised version, and its 2015 data is incomplete.",
})
OVERRIDES.update({
    "Verbund": {"sources used": "Energy-Charts", "reported figure forecast": "Quarterly hydropower generation (4,793 GWh in July to September 2026)",
                "the signal in one sentence": "Austria's hydropower output from Energy-Charts, summed over the quarter and compared with a year earlier.",
                "main pitfall": "In years with normal water the forecast beats simple forecasts only about 60 to 70% of the time; price moves as much of the result as volume does."},
})

# Hexcel on Airbus and Boeing deliveries (studies/c_hexcel), 18 Dec 2026. A clear failure, not independently reviewed.
TEST_RESULT.update({
    "Hexcel": _ct("c_hexcel") + "skip. Airbus A350 and A320-family and Boeing 787 deliveries, weighted by rough material content per aircraft, forecast Hexcel's quarterly commercial aerospace sales in only 5 of 30 quarters against the hardest simple forecast (miss 40.5% against 11.2%), 3 of 14 outside 2020 to 2023 (15.8% against 5.8%) and 2 of the last 8. Hexcel ships material months before aircraft are delivered and its customers' stock changes swamp the link: outside 2020 to 2023, delivery growth in the same quarter has no correlation with Hexcel's sales growth (-0.09). Production rates, not deliveries, would be the signal to try.",
})

# Suburban Propane on NOAA propane-weighted heating degree days (studies/c_suburban_propane), 18 Dec 2026. Not a pass; not independently reviewed.
TEST_RESULT.update({
    "Suburban Propane Partners": _ct("c_suburban_propane") + "build with caution, weakly. NOAA's free daily heating degree days, weighted by homes heating with propane, fitted to Suburban's retail gallons in the two heating quarters on earlier winters only, cut the average miss (5.4% against 8.3%) but won only 15 of 26 winters against the hardest simple forecast, 9 of 18 outside 2020 to 2023, and 2 of the last 8, where it missed by more (5.8% against 4.7%). The fit learned a 3%-a-year volume decline from 2009 to 2016 that has since eased, so it now forecasts too low. Weather is known about 40 days before results and Suburban publishes no earlier volume figure. NOAA's degree-day files are not in the original source list.",
})

# Genting Singapore on Singapore visitor arrivals (studies/c_genting_singapore), 18 Dec 2026. Not a pass; not independently reviewed.
TEST_RESULT.update({
    "Genting Singapore": _ct("c_genting_singapore") + "skip. Singapore's monthly visitor arrivals by air, times revenue a year earlier and the recent drift between the two, forecast Genting Singapore's quarterly revenue in only 3 of 11 quarters from 2024 against the hardest simple forecast (miss 14.1% against 8.4%) and 2 of the last 8. Arrivals grew a steady 0 to 15% a year while revenue swung from -20% to +62% with high-roller volume and win rate. Air plus land arrivals and arrivals from China did as badly. Company figures were read through the owner's Quartr connection (from 2021 only); the signal is free.",
})

# MAA on Zillow asking rents (studies/c_maa), 18 Dec 2026. Not a pass; not independently reviewed.
TEST_RESULT.update({
    "Mid-America Apartment Communities": _ct("c_maa") + "skip. Zillow's free rent index for MAA's 12 largest Sunbelt cities, fitted on earlier quarters, forecast MAA's blended lease rate growth in 14 of 26 quarters overall (miss 1.23 against 1.85 points), all of the edge from the 2021-22 rent boom; outside 2020 to 2023 it won 2 of 11 (0.84 against 0.51 points) and none of the last 8. MAA's blended figure dips every fourth quarter and half of it is renewals, which asking rents do not see; MAA also reports the next month's pricing in each release.",
})

# Orsted on national offshore wind output (studies/c_orsted), 18 Dec 2026. Not a pass; not independently reviewed.
TEST_RESULT.update({
    "Orsted": _ct("c_orsted") + "skip. Offshore wind output in Denmark, Germany and the Netherlands from Energy-Charts, times Orsted's generation a year earlier and the recent drift between the two, forecast Orsted's quarterly offshore generation in only 1 of 11 quarters from 2024 against the hardest simple forecast (miss 14.4% against 5.5%) and none of the last 8. National output grows with every company's new farms, while Orsted's jumps with its own openings and stake sales. Clean free UK offshore data stops in 2022 (Elexon's series is flawed), so the UK could not be scored properly. Company figures were read through the owner's Quartr connection; the signal is free. A count of Orsted's own farms (Elexon publishes output per British wind farm) was not tested.",
})

# Antofagasta on the World Bank copper price (studies/c_antofagasta), 18 Dec 2026. Not a pass; not independently reviewed.
TEST_RESULT.update({
    "Antofagasta": _ct("c_antofagasta") + "build with caution. The method fixed in advance (the year's average copper price from the World Bank's free monthly series times last year's ratio of realised to copper price) cut the miss of Antofagasta's yearly realised copper price (8.4% against 11.5%) but won only 11 of 19 years against the hardest simple forecast and 8 of 15 outside 2020 to 2023, and did worse than the plain copper price (5.5%). A side version also fixed in advance, the average copper price plus a fitted share of the year's change in price (provisional pricing of unsettled sales), missed by 1.3% and won 13 of 14 years, 10 of 10 outside 2020 to 2023, but needs six years to fit so has two too few years, and was not the chosen form. It is the one to test forward from full-year 2026. Company figures were read through the owner's Quartr connection; the signal is free.",
})

# Checkpoint audit, 18 Dec 2026 (six independent auditors): corrected texts. These replace the earlier entries for the same rows.
TEST_RESULT.update({
    "Orsted": _ct("c_orsted") + "not testable with the signal fixed in advance. National offshore wind output for the UK, Denmark, Germany and the Netherlands could not be built cleanly: Energy-Charts stops splitting UK wind in 2022 and Elexon's GB series is broken, leaving 8 quarters from 2024 (2 of 8 won). A side check chosen afterwards, Denmark, Germany and the Netherlands only, won 1 of 11 quarters from 2024 (miss 14.4% against 5.5%): national output grows with every company's farms, while Orsted's jumps with its own openings and stake sales. The idea as written (wind speed at Orsted's farm sites) and a count of Orsted's own farms are untested. Company figures were read through the owner's Quartr connection.",
    "TUI": _AM + "not testable as a fixed test: no form was fixed for TUI before scoring. The form fixed for the other airlines (flight growth with the recent drift) won 5 of 11 quarters from 2024 against the hardest of seven simple forecasts (miss 2.94% against 3.43%); flight growth alone won 7 of 11 (2.57%) but was picked after the fact. Only 11 quarters exist outside 2020 to 2023, and Eurocontrol regrouped TUI's airlines during 2026.",
    "Antofagasta": _ct("c_antofagasta") + "skip for the method fixed in advance (corrected at the 18 Dec 2026 audit). The year's average copper price times last year's realised-to-copper ratio won only 8 of 19 years against the hardest simple forecast once the newest published figure (the same year's first-half price) was included, 7 of 15 outside 2020 to 2023 with a miss barely smaller (9.2% against 9.4%), and 2 of the last 8; the plain copper price did better (5.5%). A side version fixed in advance, the average copper price plus a fitted share of the year's change in price (provisional pricing of unsettled sales), missed by 1.3% and won 14 of 14 years, 10 of 10 outside 2020 to 2023, but was not the main form and has two too few years; it is being tested forward from full-year 2026. Company figures were read through the owner's Quartr connection; the signal is free.",
    "Suburban Propane Partners": _ct("c_suburban_propane") + "build with caution, weakly. NOAA's free daily heating degree days, weighted by homes heating with propane, fitted to Suburban's retail gallons in the two heating quarters on earlier winters only, cut the average miss (5.4% against 7.5%) but won only 15 of 27 winters against the hardest simple forecast, 11 of 19 outside 2020 to 2023 (5.5% against 7.2%), and 2 of the last 8. The fit learned a 3%-a-year volume decline from 2009 to 2016 that has since eased, so it now forecasts too low. Weather is known about 40 days before results and Suburban publishes no earlier volume figure. Numbers corrected at the 18 Dec 2026 audit (the reader had skipped fourth-quarter figures). NOAA's degree-day files are not in the original source list.",
})
OVERRIDES.update({
    "Suburban Propane Partners": {"the signal in one sentence": "NOAA's daily heating degree days weighted by homes heating with propane, summed over each heating quarter, against a year earlier."},
})

# Recruit Holdings (studies/c_recruit), 18 Dec 2026: not testable, no scoring run.
TEST_RESULT.update({
    "Recruit Holdings": _ct("c_recruit") + "not testable yet. Recruit gives HR Technology revenue in US dollars only on its new segment layout from April 2024 (10 quarters, now including its Japanese job sites); the older series is in yen on the old layout. Indeed's job-postings index starts in February 2020. Neither gives 12 comparable quarters outside 2020 to 2023. In the quarter to September 2026 US revenue rose about 36% while US postings were close to flat, so price per posting would have to be part of any signal. Retest from the quarter to March 2027.",
})

# Adani Power on the CEA daily generation report (studies/c_adani_power), 19 Dec 2026; new idea 1 of the 18 Dec idea run.
# Verdict after three independent reviews (future data, source figures, verdict against the rules).
NEW_ROWS += [
    R("Coal power generation", "Adani Power", "ADANIPOWER, NSE (also BSE)",
      "Quarterly units sold (26.4 billion units in July to September 2026)",
      "The Central Electricity Authority's free daily generation report, summed over Adani Power's own plants for the quarter, times last quarter's ratio of units sold to that sum.",
      "Central Electricity Authority daily generation report (npp.gov.in)",
      "Units sold are what Adani's plants generate less what they use themselves, so the plant-by-plant generation in the report moves almost one for one with sales; last quarter's ratio absorbs the plants the report does not show (chiefly Godda, which exports to Bangladesh).",
      "Results and presentation 24 to 45 days after quarter end (26 January 2026 for October to December 2025). No earlier volume announcement found on the investor page.",
      "About 21 to 40 (the quarter-end file is up the day after the quarter ends; measured)",
      "Over 75%: units sold drive power sales, nearly all of revenue",
      "Report files from 2018 (earlier years exist, not downloaded)", "33 (17 outside 2020 to 2023)", "Daily",
      "Plants Adani buys must be added on the right date, and whether its half-owned Muthiara plant is in units sold is unverified; the ratio has drifted up from 0.93 to 1.16 since 2023.",
      "None found: Indian government data published free on the National Power Portal.",
      (3, 5, 4, 5, 4),
      "https://npp.gov.in/publishedReports ; https://www.adanipower.com/investors/investor-downloads ; see studies/c_adani_power/reported.csv for the document behind each quarter"),
]
TEST_RESULT.update({
    "Adani Power": _ct("c_adani_power") + "build with caution, close to worth building. Adani's own plants in the government's free daily generation report, times last quarter's ratio of units sold to that sum, forecast quarterly units sold in 26 of 29 quarters against the average of the last four quarters (miss 1.9% against 14.4%), 11 of 14 outside 2020 to 2023 (2.0% against 9.2%) and 16 of 17 against 'same as last quarter', and 6 of 8 of the last 8, about three weeks before results. Held at caution because three of the last eight quarters were seen before the method was fixed, the pass against the four-quarter average rests on two quarters, and whether the half-owned Muthiara plant is in units sold is unverified (one timing fails the bars). Three independent reviewers agreed. Re-score after the results of late January, April and July 2027; a forward forecast is saved from the 31 December 2026 file.",
})

# Eneva on ONS per-plant generation (studies/c_eneva), 19 Dec 2026; new idea 2 of the 18 Dec idea run.
# Verdict after three independent reviews (future data, source figures, verdict against the rules).
NEW_ROWS += [
    R("Thermal power generation", "Eneva", "ENEV3, B3 (Brazil)",
      "Quarterly thermal net generation (2,105 GWh in July to September 2026)",
      "Brazil's grid operator's free hourly output of each of Eneva's gas and coal plants, summed over the quarter, times last quarter's ratio of reported generation to that sum.",
      "ONS hourly generation by plant (Brazil)",
      "The grid operator meters the same plants Eneva reports, gross; last quarter's ratio carries the gap to net output. Brazil's thermal plants run only when the operator calls on them, so the figure swings by tens of percent and simple forecasts miss by about half.",
      "Operational release 14 to 19 days after quarter end since late 2022 (19 Oct 2026 for July to September 2026); before that, results 5 to 12 weeks after. No earlier notice gives generation.",
      "About 11 to 15 (data one day behind; result holds with the last 3 to 15 days left out)",
      "Over 75%: the figure is the company's whole thermal generation, the core of its power business",
      "Plant data from 2000; Eneva's generation totals from 2016Q3", "37 (21 outside 2020 to 2023)", "Daily",
      "Each monthly file is rewritten until the end of the next month, so release-day values are unverified; new plants' test output and later restatements give occasional 4 to 5% misses.",
      "Open data under CC-BY: credit ONS and say what was changed.",
      (4, 5, 4, 5, 4),
      "https://dados.ons.org.br/dataset/geracao-usina-2 ; https://ri.eneva.com.br/informacoes-financeiras/central-de-resultados/ ; see studies/c_eneva/reported.csv for the document behind each quarter"),
]
TEST_RESULT.update({
    "Eneva": _ct("c_eneva") + "build with caution, close to worth building. Brazil's grid operator's free hourly output of Eneva's own thermal plants, times last quarter's ratio of reported to that sum, forecast quarterly thermal generation in 36 of 37 quarters against the average of the last four quarters (miss 2.3% against 53%), 21 of 21 outside 2020 to 2023 (1.6% against 61%) and 8 of the last 8, with 5 of 5 on the quarters not seen before freezing, 11 to 15 days before the operational release. Held at caution because three of the last eight quarters were seen before the method was fixed, the release-day versions of the monthly files are unverified (they are rewritten for a month), and the dataset dates from May 2024. Three independent reviewers agreed. A forward forecast for October to December 2026 is to be saved in early January 2027.",
})

# Norsk Hydro on the World Bank aluminium price (studies/c_norsk_hydro), 19 Dec 2026; new idea 3 of the 18 Dec idea run.
# Verdict after three independent reviews (future data, source figures, verdict against the rules).
NEW_ROWS += [
    R("Aluminium", "Norsk Hydro", "NHY, Oslo Bors",
      "Quarterly realised LME aluminium price (USD 3,240 per tonne in July to September 2026)",
      "The World Bank's free monthly aluminium price, delayed 1.5 months as Hydro says its realised price lags the market, less the effect of the strategic hedges Hydro discloses (tonnes and price).",
      "World Bank Pink Sheet",
      "Hydro sells its metal at the market price of about 1.5 to 2 months earlier, apart from the share it has fixed in advance through hedges, so the delayed market price, adjusted for the hedges, should equal its realised price.",
      "With each set of results Hydro states the price at which it has already sold 50 to 85% of the next quarter (its booking), about 5 weeks before this forecast can be made; results come 3 to 7 weeks after the quarter.",
      "About 44 to 93 (median 51; assumed, the World Bank's publication day not measured)",
      "50 to 75%: the realised price sets the revenue of the Aluminium Metal business with volume, one of Hydro's largest; it is a price, not a volume",
      "World Bank prices from 1960; Hydro's figure from 2012 here", "59 (41 outside 2020 to 2023)", "Monthly",
      "The method is Hydro's own published recipe and its booking already covers most of the quarter; against the booking the edge is narrow and depends on the exact delay chosen.",
      "None: World Bank data is free with attribution.",
      (5, 3, 5, 5, 5),
      "https://www.worldbank.org/en/research/commodity-markets ; https://www.hydro.com/en/global/investors/reports-and-presentations/quarterly-reports/ ; see studies/c_norsk_hydro/reported.csv for the document behind each quarter"),
]
TEST_RESULT.update({
    "Norsk Hydro": _ct("c_norsk_hydro") + "build with caution. The World Bank's free monthly aluminium price, delayed 1.5 months as Hydro says, less the effect of Hydro's disclosed strategic hedges, forecast its quarterly realised LME price far better than forecasts from its own past figures (37 of 40 quarters outside 2020 to 2023, miss 0.74% against 4.03%; 8 of the last 8). But against Hydro's own booking (the price at which it had already sold most of the quarter, published five weeks earlier), which the rules count as a simple forecast, it won 31 of 41 outside 2020 to 2023 (0.78% against 1.96%) and 7 of the last 8, with 24 of 33 before the last 8, so the pass hangs on one quarter; the delay and hedge term were chosen after seeing some quarters, and a 1.75-month delay fails. Three independent reviewers agreed. It is Hydro's own published recipe, so not a market edge.",
})

# US railroads panel on STB weekly carloads (studies/c_rail_panel), 19 Dec 2026; new idea 4 of the 18 Dec idea run. Not a pass; not independently reviewed.
NEW_ROWS += [
    R("Railroads", "US railroads panel: Union Pacific, CSX, Norfolk Southern (revenue)", "UNP (NYSE), CSX (Nasdaq), NSC (NYSE)",
      "Quarterly total operating revenue (Union Pacific USD 7,197m in July to September 2026)",
      "Each railroad's own weekly carloads filed with the US rail regulator, averaged over the quarter, times last quarter's revenue per car, with a diesel fuel-surcharge term.",
      "STB rail service data (EP 724); EIA open data; SEC EDGAR APIs",
      "Revenue is roughly cars moved times revenue per car; the fuel surcharge follows the diesel price with about a two-month delay.",
      "Results about three weeks after quarter end; weekly volumes are also published within days elsewhere.",
      "About 10 to 15 (assumed)",
      "Over 75%: carloads cover every freight business, about 93 to 95% of revenue",
      "Carloads from March 2017", "38 per railroad (22 outside 2020 to 2023)", "Weekly",
      "The form was written after seeing 2017 to 2026 and no earlier carload record exists; it wins only 64 to 73% of quarters.",
      "None: US government data.",
      (2, 5, 4, 5, 4),
      "https://www.stb.gov/reports-data/rail-service-data/ ; see studies/c_rail_panel/revenue.csv for the filing behind each quarter"),
]
TEST_RESULT.update({
    "US railroads panel: Union Pacific, CSX, Norfolk Southern (revenue)": _ct("c_rail_panel") + "build with caution for all three. Each railroad's own weekly carloads times last quarter's revenue per car, with a diesel fuel-surcharge term, roughly halved the miss of 'same as last quarter' on quarterly revenue outside 2020 to 2023 (Union Pacific 1.64% against 2.64%, CSX 1.13% against 2.90%, Norfolk Southern 1.08% against 2.66%) but won only 14, 16 and 16 of 22 quarters, and 7, 6 and 6 of the last 8. Every quarter was seen before the method was written, and the planned unseen 2015-2017 test is impossible: the railroads' weekly filings before March 2017 have no carloads. Needs a forward test from 2026Q4.",
})

# MARA on its own mining pool's on-chain blocks (studies/c_mara), 19 Dec 2026; new idea 5 of the 18 Dec idea run.
# Verdict after three independent reviews (future data, source figures, verdict against the rules).
NEW_ROWS += [
    R("Bitcoin mining", "MARA Holdings", "MARA, Nasdaq",
      "Bitcoin produced (monthly to September 2025, 736 BTC that month; quarterly since, 2,247 BTC in July to September 2026)",
      "The rewards of the blocks found by MARA's own mining pool, counted on the public bitcoin blockchain through the free mempool.space explorer, times last period's ratio of bitcoin produced to those rewards.",
      "mempool.space mining API",
      "MARA mines mostly through its own pool, so the pool's block rewards are most of what it produces; last period's ratio carries its joint ventures and the hashrate it points elsewhere.",
      "Monthly production release 0.5 to 5.5 days after month end until September 2025; since then only the quarterly letter, about six weeks after the quarter.",
      "Monthly about 0.5 to 5 (measured); quarterly about 40 to 55",
      "Over 75%: bitcoin produced drove nearly all revenue until late 2026",
      "Blocks from May 2021", "21 months outside 2020 to 2023 (monthly figure discontinued)", "Real time",
      "MARA stopped monthly releases after September 2025, so the monthly result cannot be extended; the quarterly version has too few quarters yet.",
      "mempool.space's terms disclaim warranty and set no limits on use.",
      (2, 5, 3, 5, 5),
      "https://mempool.space/api/v1/mining/pool/marapool/blocks ; https://ir.mara.com/news-events/press-releases ; see studies/c_mara/reported.csv for the release behind each month"),
]
TEST_RESULT.update({
    "MARA Holdings": _ct("c_mara") + "build with caution, close to worth building. The rewards of blocks found by MARA's own mining pool, counted on the public blockchain, times last month's ratio of bitcoin produced to them, forecast its monthly bitcoin produced in 20 of 21 months from January 2024 to September 2025 against 'same as last month' (miss 1.47% against 15.45%), 12 of 13 before the last 8 and 8 of the last 8, with 6 of 6 on the months not seen before freezing; still 17 of 21 with the last 3 days of each month left out. The lead is 12 to 132 hours. Held at caution because two of the last eight months had been seen before the method was fixed; it cannot be lifted on the monthly figure, which MARA stopped publishing after September 2025. Three independent reviewers agreed. Next: a forward test on the quarterly figure.",
})

# Orsted on Elexon per-farm metered output (studies/c_orsted_farms), 19 Dec 2026; new idea 6 of the 18 Dec idea run. Not a pass; not independently reviewed.
NEW_ROWS += [
    R("Offshore wind", "Orsted (UK wind farms, metered output)", "ORSTED, Nasdaq Copenhagen",
      "Quarterly offshore power generation in the United Kingdom (2,220 GWh in July to September 2026)",
      "Elexon's free half-hourly metered output of each of Orsted's British offshore wind farms, summed over the quarter and weighted by Orsted's share in each farm.",
      "Elexon BMRS (Insights API)",
      "Orsted's UK figure is the output of its British farms counted at its share, so the metered output of those farms, weighted the same way, should match it almost exactly.",
      "Interim and annual reports about five weeks after the quarter; no earlier UK generation figure.",
      "About 28 (data about a week after each day; assumed)",
      "50 to 75%: the UK is about 55 to 60% of Orsted's offshore generation, the core of its main business",
      "Metered unit data from February 2019", "29 (14 outside 2020 to 2023)", "Daily",
      "Orsted counts some farms at its accounting share, not its ownership share (from December 2024), so the weights must follow its reporting basis.",
      "Elexon's BMRS Data Licence; the owner allowed use.",
      (4, 4, 4, 4, 3),
      "https://data.elexon.co.uk/bmrs/api/v1/datasets/B1610/stream ; see studies/c_orsted_farms/stakes.csv and reported.csv for the reports behind each share and quarter"),
]
TEST_RESULT.update({
    "Orsted (UK wind farms, metered output)": _ct("c_orsted_farms") + "skip for the method fixed in advance; the corrected count is under forward test. Elexon's metered output of Orsted's British wind farms, weighted by Orsted's ownership share, matched its UK generation within about 1% until 2024 but ran about 22% low from December 2024, when Orsted began counting several farms at its accounting share rather than its ownership share: 2 of 11 quarters outside 2020 to 2023 against the hardest simple forecast (miss 15.1% against 7.6%), 1 of the last 8. Weighted by Orsted's own accounting share (chosen after reading its definition) it missed by 0.8% and won 9 of 11 and 8 of the last 8, but that side form cannot decide the verdict. Forecasts for October to December 2026 are to be saved before the annual report.",
})

# Malta International Airport on its own monthly passenger notices (studies/c_malta_airport), 19 Dec 2026; new idea 7 of the 18 Dec idea run. Not a pass; not independently reviewed.
NEW_ROWS += [
    R("Airports", "Malta International Airport", "MIA, Malta Stock Exchange",
      "Half-year revenue (H1 2026: EUR 82.5m, up 14.8%), with the second half as full year minus first half",
      "The airport's own monthly passenger announcements on the Malta Stock Exchange, added up over the half, times last year's revenue for the same half.",
      "Malta Stock Exchange company announcements",
      "Malta's only airport earns from passengers both directly (charges) and through shops, parking and property, so revenue should move with passengers.",
      "Interim results in late July or early August, full-year results in late February; full-year revenue guidance (a floor) in January and July.",
      "5 to 48 days, about 30 on average (the June and December traffic notices come out about 10 days after the month)",
      "100%: all of the company's revenue",
      "Monthly passengers from 2010; half-year revenue from 2013 (before 2019 only in interim reports on the company's website)", "24 scored (16 outside 2020 to 2023)", "Monthly",
      "Revenue per passenger moves unevenly from half to half; some months are printed only as a growth rate; MIA's guidance is a floor it beats every year.",
      "Public exchange announcements; no stated limits found (unverified). Interim reports before 2019 from Wayback Machine copies of maltairport.com.",
      (3, 3, 4, 4, 4),
      "https://cdn.borzamalta.com.mt/download/announcements/MIA488.pdf ; see studies/c_malta_airport/halves.csv and halfpax.csv for the source of each figure"),
]
TEST_RESULT.update({
    "Malta International Airport": _ct("c_malta_airport") + "skip. Last year's revenue for the same half, scaled by the airport's own passenger growth and by the last half's change in revenue per passenger, won 8 of 16 halves outside 2020 to 2023 against 'same half a year ago times the last half's growth' (miss 3.55% against 3.68%), 5 of the last 8. Passengers alone, without the revenue-per-passenger adjustment, did better (10 of 16, miss 2.78%), but that side form cannot decide the verdict; it is under forward test from July to December 2026. Before 2019 the exchange notices gave no half-year revenue; it was read from archived interim reports.",
})

# Millat Tractors on PAMA's monthly count of its tractor sales (studies/c_millat), 19 Dec 2026; new idea 8 of the 18 Dec idea run. Reviewed by three independent reviewers.
NEW_ROWS += [
    R("Autos & machinery", "Millat Tractors", "MTL, Pakistan Stock Exchange",
      "Quarterly net sales (Jul-Sep 2026: PKR 10.9bn against 7.5bn a year earlier)",
      "PAMA's monthly count of Millat's own Massey Ferguson tractor sales, times last year's sales per tractor for the quarter, adjusted by last quarter's change in sales per tractor.",
      "PAMA monthly production and sales of vehicles",
      "PAMA's number is Millat's own factory dispatches; tractors are 85 to 96% of its sales and units swing far more than price.",
      "Quarterly reports 3 to 4 weeks after September and March quarters, about 7 weeks after December, about 11 weeks after June; no monthly company disclosure found.",
      "About 2 weeks for September and March quarters (assumed PAMA posting on the 10th; unmeasured), about 5 weeks for December, about 2 months for June",
      "85 to 96%: tractors are nearly all its sales",
      "Monthly units from July 2007; quarterly reports from 2007 on the company site", "69 scored (53 outside 2020 to 2023)", "Monthly",
      "PAMA's posting dates are not shown and are unmeasured for past months; the yearly workbook may hold revised figures; a 2024 merger and export sales change sales per tractor.",
      "PAMA: robots allow it, no stated limits found (unverified). Millat's reports on its own site, robots allow all.",
      (3, 5, 5, 4, 4),
      "https://pama.org.pk/monthly-production-sales-of-vehicles/ ; see studies/c_millat/reported.csv and units_monthly.csv for each figure's source"),
]
TEST_RESULT.update({
    "Millat Tractors": _ct("c_millat") + "build with caution, close to worth building (three independent reviewers agreed). PAMA's monthly count of Millat's own tractor sales, times last year's sales per tractor and last quarter's change in it, beat the average of the same quarter 1 and 2 years ago in 50 of 53 quarters outside 2020 to 2023 (miss 5.9% against 36.0%), 44 of 45 before the last 8 and 6 of the last 8 (3 of 3 not seen before freezing). Held at caution because 5 of the last 8 quarters were seen before the method was fixed, one last-8 win hangs on a merger restatement (5 of 8 on the printed quarter), and PAMA's posting date is assumed (the 10th; every count holds to the 20th). A forward test of October to December 2026 is set up.",
})

# Canadian Pacific Kansas City on its own weekly revenue ton-miles (studies/c_cpkc), 19 Dec 2026; new idea 9 of the 18 Dec idea run. Not a pass; checked by two independent reviewers.
NEW_ROWS += [
    R("Land transport & footfall", "Canadian Pacific Kansas City (weekly ton-miles)", "CP, NYSE and TSX",
      "Quarterly total revenue, CAD (Q3 2026: C$4,219m)",
      "The railway's own weekly revenue ton-miles added up over the quarter, times last quarter's revenue per ton-mile, with a diesel fuel-surcharge term and a US dollar term.",
      "CPKC investor site weekly key metrics",
      "Revenue ton-miles count the freight carried and how far, which is what the railway charges for; freight is about 97% of revenue.",
      "Results about 3 to 4 weeks after each quarter; the weekly figure is posted every Monday for the week to Saturday.",
      "7 to 28 days (median 15 before the 2023 merger, 22 after); posting time measured once, otherwise assumed Monday",
      "About 97%: freight revenue",
      "Weekly CP ton-miles from 2016 (2016 from an archived page), combined CPKC from 2022; revenue in SEC XBRL from 2014", "39 scored (15 unseen outside 2020 to 2023)", "Weekly",
      "The fuel term's fixed $2.00 blows up when diesel nears $2; the merger changed the basis in 2023; CP once pre-announced a quarter's revenue at an investor day.",
      "Company investor site (robots allow, 10 s crawl delay); file host s21.q4cdn.com allowed by the owner for CPKC's files on 19 Dec 2026 though its robots.txt answered 403.",
      (2, 4, 4, 4, 5),
      "https://investor.cpkcr.com/key-metrics/ ; see studies/c_cpkc/weekly.csv and revenue.csv for each figure's source"),
]
TEST_RESULT.update({
    "Canadian Pacific Kansas City (weekly ton-miles)": _ct("c_cpkc") + "build with caution. The railway's own weekly ton-miles times last quarter's revenue per ton-mile, with a fuel and a US dollar term, beat 'same as last quarter' in 10 of 15 unseen quarters of Canadian Pacific alone in 2016 to 2019 (miss 4.74% against 5.72%), one short of the 70% bar; in Q3 2018 CP had pre-announced revenue within 0.1% before the weekly figures were complete. One quarter (Q3 2016) missed by 37% because the fuel term's fixed $2.00 blows up when diesel is near $2; the plain ton-mile ratio, a side form that cannot decide, won 12 of 15 (1.91%). After the 2023 merger the method won 9 of 11 (1.53% against 4.57%) and 6 of the last 8, but those quarters were seen when it was chosen. A forward test of October to December 2026 is set up, with the weekly files now saved daily. An additive fuel term (1 + 0.05 x the change in diesel), fixed on 20 Dec 2026 after this result, would have won 11 of 15 (1.60%), but that is hindsight; both forms are now in the forward test.",
})

# Indus Motor on PAMA's monthly count of its Toyota sales (studies/c_indus), 20 Dec 2026; new idea 10 of the 18 Dec idea run. Checked by two independent reviewers.
NEW_ROWS += [
    R("Autos & machinery", "Indus Motor Company", "INDU, Pakistan Stock Exchange",
      "Quarterly net sales (Jul-Sep 2026: PKR 74.0bn)",
      "PAMA's monthly count of Indus's own locally assembled Toyotas (cars, plus Fortuner and pickups weighted 2.2), times last year's sales per weighted unit for the quarter, adjusted by last quarter's change in sales per unit.",
      "PAMA monthly production and sales of vehicles",
      "PAMA's number is Indus's own factory dispatches of locally built Toyotas; imported cars and parts (3.5 to 12% of sales) are not counted.",
      "Quarterly reports 2.5 to 9 weeks after each quarter; no monthly company disclosure found.",
      "About 2 weeks for September and March quarters (assumed PAMA posting on the 10th; counts hold to the 20th), about 5 to 7 weeks for December and June",
      "88 to 96%: locally assembled vehicles; the rest is imported cars and parts",
      "Monthly units from July 2007; quarterly reports from 2013 on the company site (six reports of fiscal 2019 and 2020 missing)", "39 scored (26 outside 2020 to 2023)", "Monthly",
      "The pass rests on one quarter won by 0.46 points; the 2.2 weight is a judgement and 2.4 fails; PAMA's posting dates are unmeasured; sales per car swings with taxes, duties and the rupee.",
      "PAMA: robots allow it, no stated limits found (unverified). Indus's reports on its own site, robots allow it, no terms page found. The PSX data portal forbids robots in its terms and is not used.",
      (3, 5, 4, 4, 4),
      "https://pama.org.pk/monthly-production-sales-of-vehicles/ ; see studies/c_indus/reported.csv and units_monthly.csv for each figure's source"),
]
TEST_RESULT.update({
    "Indus Motor Company": _ct("c_indus") + "build with caution. PAMA's monthly count of Indus's own Toyotas (cars plus 2.2 x Fortuner and pickups), times last year's sales per weighted unit and last quarter's change in it, beat 'same as last quarter' in 19 of 26 quarters outside 2020 to 2023 (miss 7.4% against 14.4%), 14 of 18 before the last 8 and 5 of the last 8 (2 of 3 not seen before freezing). On the numbers it just meets the bar, but one quarter won by 0.46 points carries it: if it flips, 18 of 26 and 4 of 8. A weight of 2.4 instead of 2.2 fails, and so does a PAMA posting day later than the 20th. Two 2018 quarters recovered after review give 20 of 28. Imported cars and parts, 3.5 to 12% of sales, are invisible to PAMA. A forward test of October to December 2026 is ready.",
})

# Hong Kong Exchanges and Clearing on its own turnover (studies/c_hkex), 21 Dec 2026; new idea 11 of the 18 Dec idea run. HKEX's terms forbid scripts without written permission; the owner reported that permission on 21 Dec 2026. Checked by two independent reviewers.
NEW_ROWS += [
    R("Exchanges & brokers", "Hong Kong Exchanges and Clearing", "0388, Hong Kong (HKEX)",
      "Quarterly core business revenue (Q3 2026: HK$7,467m)",
      "HKEX's own daily cash turnover times last quarter's trading and clearing fees, plus margin and clearing-house fund income scaled by 3-month HIBOR, plus other lines from a year earlier.",
      "HKEX statistics archive and Monthly Market Highlights",
      "Trading and clearing fees are charged on each trade's value, but they moved only about 0.65% per 1% of turnover, and listing fees, derivatives and LME are not tracked.",
      "Quarterly results about 3 to 8 weeks after each quarter; HKEX publishes its turnover daily.",
      "16 to 61 days (median 39; assumed forecast date 3 days after quarter end)",
      "About half: trading and clearing fees; the rest is interest income, listing, data, LME and other fees",
      "Daily turnover from 1986; results announcements from 2007 on HKEXnews", "15 scored outside 2020 to 2023 (many quarters lack the interest line)", "Daily",
      "HKEX's terms forbid scripts without written permission (owner-reported permission); most quarterly reports before 2020 do not print margin-fund income, so few quarters can be scored.",
      "HKEX website terms forbid robots and programmatic access without written permission; the owner reported HKEX's permission for this research on 21 Dec 2026. HKMA data: non-commercial use with credit.",
      (4, 4, 3, 2, 2),
      "https://www.hkex.com.hk/Market-Data/Statistics/Consolidated-Reports/Securities-Statistics-Archive ; see studies/c_hkex/reported.csv"),
]
TEST_RESULT.update({
    "Hong Kong Exchanges and Clearing": _ct("c_hkex") + "skip. HKEX's own daily turnover times last quarter's fees, plus margin-fund income scaled by HIBOR, plus other lines from a year earlier, beat 'same as last quarter' in 8 of 15 quarters outside 2020 to 2023 with a miss only 6% smaller (7.0% against 7.4%), 2 of 7 before the last 8 and 4 of 11 on quarters not seen before freezing; 6 of the last 8 (4 seen). Few quarters can be scored because HKEX's quarterly reports before 2020 rarely print margin-fund income. Side forms did better (turnover only: 24 of 37, miss 30% smaller), but they cannot decide. Access rests on HKEX's written permission, reported by the owner.",
})

# DraftKings and Rush Street on state gaming revenue by operator (studies/c_draftkings), 21 Dec 2026; new idea 12 of the 18 Dec idea run. Checked by two independent reviewers.
NEW_ROWS += [
    R("Casinos & gambling", "DraftKings (state gaming revenue by operator)", "DKNG, Nasdaq",
      "Quarterly revenue (Q3 2026: $1,329.1m)",
      "DraftKings' own gross gaming revenue in New York (weekly), New Jersey (online casino and sports by brand) and Massachusetts, growth on a year earlier over the states with data in both quarters, applied to last year's revenue and adjusted by the recent ratio of revenue growth to state growth.",
      "US state online gaming revenue by operator (NY, NJ, MA, OH)",
      "State figures are DraftKings' own takings; the covered states are about 40% of its revenue from 2024 (New York alone 16% in 2023).",
      "Results 32 to 45 days after each quarter; New Jersey posts about 15 days and Massachusetts about 20 days after the month.",
      "About 1 to 3 weeks (assumed forecast date 25 days after quarter end; Ohio posts later and is left out)",
      "About 40% (New York, New Jersey, Massachusetts) from 2024",
      "New York weekly from January 2022; New Jersey by brand from 2024 (in 2025 releases); Massachusetts from March 2023", "11 scored outside 2020 to 2023", "Weekly and monthly",
      "Only 11 quarters, all seen before freezing; uncovered states, Jackpocket lottery and promotions move the ratio; New Jersey brand data starts in 2024.",
      "State regulators' sites: no rule against scripts found (New York, New Jersey); no terms page (Massachusetts, Ohio). FanDuel left out: Flutter's site forbids copying and SEC documents need personal contact details.",
      (3, 4, 2, 4, 3),
      "https://gaming.ny.gov/revenue-reports ; https://www.nj.gov/oag/ge/ ; https://massgaming.com/regulations/revenue/ ; see studies/c_draftkings"),
]
TEST_RESULT.update({
    "DraftKings (state gaming revenue by operator)": _ct("c_draftkings") + "promising but too few quarters to trust. DraftKings' own gross gaming revenue in New York, New Jersey and Massachusetts, as growth on a year earlier applied to last year's revenue with a recent-ratio adjustment, beat the hardest simple forecast in 10 of the 11 quarters from 2024 (miss 5.1% against 17.9%) and 8 of the last 8; against 'same as last quarter' 8 of 11. All 11 were seen before freezing and the edge before the last 8 was small (4 of 7), so it is held at caution until more quarters arrive. Rush Street Interactive was left out by the 15% coverage rule (5 to 15% of its revenue) and also did badly (3 of 11). FanDuel could not be included: Flutter's US revenue is not scriptable within its terms. Ohio posts too late for the forecast date and was left out.",
})

# Embraer on its own quarterly commercial jet deliveries (studies/c_embraer), 22 Dec 2026; new idea 13 of the 18 Dec idea run. Company figures and delivery counts read through Quartr (owner's standing permission). Checked by two independent reviewers.
NEW_ROWS += [
    R("Aerospace & defence", "Embraer", "EMBJ, NYSE; EMBJ3, B3",
      "Quarterly Commercial Aviation segment revenue (Q3 2026: US$696m)",
      "Embraer's own commercial jet deliveries in the quarter, weighted by size (E170/E175 x 1, larger E-Jets and E2s x 1.4), at last year's revenue per weighted jet for the same quarter.",
      "Embraer quarterly deliveries",
      "Commercial Aviation revenue is mostly jets delivered; the count is the company's own, out weeks before results.",
      "Delivery release 2 to 52 days after the quarter; results 3 to 12 weeks after the quarter.",
      "2 days to 9 weeks (at least 8 days outside 2020 to 2023; delivery release dates looked up in press coverage)",
      "About 30% of Embraer's revenue (the Commercial Aviation segment)",
      "Earnings releases from 2011 (deliveries by model to 2024Q3, then E1/E2)", "59 scored (43 outside 2020 to 2023)", "Quarterly",
      "Last 8 exactly 5 of 8 (3 of 6 unseen); 2018 segment change; recent forecasts run low; embraer.com cannot be scripted.",
      "embraer.com terms forbid copying or downloading; figures read through Quartr with the owner's permission. A live forward test needs the two delivery numbers entered by hand.",
      (4, 3, 5, 2, 4),
      "https://ri.embraer.com.br/en/ ; see studies/c_embraer/reported.csv (Quartr page link per figure)"),
]
TEST_RESULT.update({
    "Embraer": _ct("c_embraer") + "build with caution, close to worth building (two independent reviewers). Embraer's own commercial jet deliveries, weighted by size, at last year's revenue per weighted jet beat 'same quarter a year ago' in 33 of 43 quarters outside 2020 to 2023 (miss 7.0% against 18.9%) and 28 of 35 before the last 8; without the 2018 segment change, 30 of 39. Held below worth building because the last 8 are exactly 5 of 8 (3 of 6 unseen, any flipped win fails that bar) and recent forecasts run low (7 of the last 8). Delivery counts and revenue were read from the earnings releases through Quartr; embraer.com's terms forbid scripted downloads, so a forward test needs the delivery counts entered by hand.",
})

# Fanuc, J.B. Hunt and Tokyo Electron, tested side by side (studies/c_fanuc, c_jbhunt, c_tokyo_electron), 22 Dec 2026; rescouted from the screen's "test with hand work" list. Company figures read through Quartr (owner's standing permission). Each checked by two independent reviewers.
TEST_RESULT.update({
    "Fanuc": _ct("c_fanuc") + "skip (two independent reviewers). Japan's monthly machine tool orders (JMTBA, preliminary reports) times last year's ratio of Fanuc's FA orders to JMTBA orders beat 'same as last quarter' in only 8 of 17 quarters outside 2020 to 2023 (miss 14.1% against 14.8%); 2 of 9 before the last 8 and 2 of 6 on quarters never glimpsed before freezing. Fanuc's share of JMTBA orders swings between 9% and 21%. A last-quarter-ratio side form won 12 of 17 but only 20 of 33 over all years; it would need a fresh freeze.",
    "J.B. Hunt Transport Services": _ct("c_jbhunt") + "skip (two independent reviewers). Weekly containers originated by BNSF, Norfolk Southern and CSX (STB EP 724) times last year's loads per container beat 'same quarter a year ago' in 10 of 18 quarters outside 2020 to 2023 (miss 4.1% against 3.8%); 3 of 10 before the last 8 but 7 of 8 in the last 8. The skip hangs on 2024Q1 and 2024Q2 (without them 10 of 16), but dropping them would be hindsight; listed for a re-score after four more quarters. Lead about 8 days, assumed; the record holds with the last 4 weeks left out.",
    "Tokyo Electron": _ct("c_tokyo_electron") + "skip (two independent reviewers). Japan's exports of chip-making machines (HS 8486, e-Stat), first two months of the quarter, times last year's sales per yen of exports. TEL's own half-year and full-year forecasts beat it in all 9 quarters they cover, and counting them as a simple forecast (protocol rule after the airlines test; the frozen choice had excused guidance under the 21 Nov rule) leaves 4 of 11 wins outside 2020 to 2023. Against the 2-year seasonal average alone it won 8 of 11 (miss 9.0% against 16.5%), but only 11 quarters exist since TEL moved to booking sales on delivery in 2021. Its wins are all in April-June and October-December, the quarters guidance does not pin: 4 of 5, too few, needs a fresh freeze.",
})

# 22 Dec 2026, evening: American Airlines
TEST_RESULT.update({
    "American Airlines": _ct("c_american_airlines") + "build with caution (one independent reviewer). The all-airline fuel price from the US transport statistics bureau (months 1 and 2), diesel for month 3 and American's usual gap forecast its average fuel price per gallon in 12 of 18 quarters outside 2020 to 2023 (miss 1.9% against 2.6%) and 5 of the last 8, against American's own guidance where it gave a number and last quarter's price elsewhere. With guidance it adds almost nothing (1.86% against 1.89%); the gain comes from 2025, when no guidance was found. Month 2 was published later than the method assumed in 5 of the 18 quarters; counting those as not won gives 10 of 18. American's own monthly fuel data is far closer but comes out after its results.",
})

# USS, Genmab and Embraer's business jets, tested side by side (studies/c_uss, c_genmab, c_embraer_exec), 22 Dec 2026; ideas 1 to 3 of the 22 Dec idea run. Each checked by one independent reviewer.
NEW_ROWS += [
    R("Used-car auctions", "USS", "4732, Tokyo Stock Exchange",
      "Quarterly auto-auction segment sales (JPY 24,176m in July to September 2026)",
      "USS's own monthly counts of cars entered and cars sold at its auctions, times last quarter's fees, plus last quarter's other auction sales.",
      "USS monthly used-car auction counts (Japan)",
      "USS charges set fees per car, not a share of the price, so cars times last quarter's fees gives most of its auction sales.",
      "The counts are USS's own and come out 5 to 10 days after quarter end; results 5 to 6 weeks after. No earlier sales figure found.",
      "23 to 34 (measured: count dates known for 46 quarter-ends)",
      "77% of sales (auction segment, April to September 2026)",
      "Monthly counts from 2000; segment sales and fees from 2013 here", "47 scored (31 outside 2020 to 2023)", "Monthly",
      "Fee rises are missed for a quarter: April to June won only 1 of the last 5. All of the last 8 quarters were seen before the test. Anyone can do the sum.",
      "None found: no robots file, and the terms do not forbid scripts.",
      (4, 5, 5, 5, 5),
      "https://www.ussnet.co.jp/en/ir/library/monthly/index.html ; see studies/c_uss/extraction/uss_reported.csv for the document behind each quarter"),
    R("Biotechnology", "Genmab", "GMAB, Nasdaq Copenhagen and Nasdaq",
      "Quarterly royalty on the cancer drug Darzalex (US$751m in July to September 2026)",
      "Johnson & Johnson's Darzalex sales put through the contract's yearly royalty steps (12% to 20%), times last quarter's ratio of royalty to that sum.",
      "Johnson & Johnson quarterly sales by product",
      "Johnson & Johnson sells the drug and pays Genmab a contractual share of its sales; the share rises in steps as the year's sales grow.",
      "Genmab repeats the drug's sales on Johnson & Johnson's results day but not the royalty; its own report follows 2 to 4 weeks later.",
      "14 to 29 (measured for every quarter)",
      "63% of revenue in July to September 2026",
      "Royalty and drug sales from 2016", "39 against the benchmark (23 outside 2020 to 2023)", "Quarterly",
      "Arithmetic on public numbers, so analysts can do it the same day. Six of the last 8 quarters were seen before the test. Contract deductions and yearly exchange-rate resets cause occasional misses of 6 to 10%.",
      "Genmab's investor site refuses scripts; figures were read through Quartr with the owner's permission. Johnson & Johnson's release is free on its site.",
      (4, 4, 4, 3, 4),
      "https://investor.jnj.com/ ; see studies/c_genmab/extraction/genmab_reported.csv for the document behind each quarter"),
    R("Aerospace & defence", "Embraer (business jets)", "EMBJ, NYSE; EMBJ3, B3",
      "Quarterly Executive Aviation segment revenue (US$655m in July to September 2026)",
      "Embraer's own business jet deliveries, larger jets weighted 2.5 (4 before 2015), at last year's revenue per weighted jet for the same quarter.",
      "Embraer quarterly deliveries",
      "The segment's revenue is mostly jets handed over; the counts come out before results.",
      "Delivery release 2 to 52 days after the quarter; results 4 to 12 weeks after.",
      "2 days to 9 weeks (at least 8 days outside 2020 to 2023)",
      "19% to 36% of revenue in the quarters looked at",
      "Revenue and deliveries from 2010", "59 scored (43 outside 2020 to 2023)", "Quarterly",
      "The pass hangs on one quarter; larger jets range from about $17m to $30m; services left the segment in 2018; the last two forecasts were 9% too low.",
      "embraer.com terms forbid copying or downloading; figures read through Quartr with the owner's permission. A live forward test needs the two counts entered by hand.",
      (3, 3, 5, 2, 4),
      "https://ri.embraer.com.br/en/ ; see studies/c_embraer_exec/extraction/exec_reported.csv (Quartr page link per figure)"),
]
TEST_RESULT.update({
    "USS": _ct("c_uss") + "build with caution, close to worth building (one independent reviewer). USS's own monthly car counts at last quarter's fees beat 'same quarter a year ago times latest growth' in 25 of 31 quarters outside 2020 to 2023 (miss 0.9% against 2.8%) and 7 of the last 8, 23 to 34 days before results. The 2015 to 2019 quarters, never tried before, won 16 of 20 by themselves. Held one step lower because the idea scout had tried the method on all 11 quarters since 2024. April to June won only 1 of the last 5, always too low, as fee rises are missed for a quarter.",
    "Genmab": _ct("c_genmab") + "build with caution, close to worth building (one independent reviewer). Johnson & Johnson's Darzalex sales put through the contract's royalty steps, times last quarter's ratio, beat the benchmark (year ago times latest growth; Genmab's own guidance in October to December) in 20 of 23 quarters outside 2020 to 2023 (miss 1.9% against 10.7%) and 7 of the last 8, 14 to 29 days before Genmab reports. Held one step lower because six of the last 8 quarters had been seen before the test. It is arithmetic on public numbers. The first run showed 20 of 22; the review corrected how the benchmark was chosen.",
    "Embraer (business jets)": _ct("c_embraer_exec") + "build with caution (one independent reviewer). Embraer's business jet deliveries, weighted by size, at last year's revenue per weighted jet beat the benchmark (average of the same quarter in the last two years; Embraer's own guidance in October to December 2012 to 2018) in 31 of 43 quarters outside 2020 to 2023 (72%, miss 11.9% against 27.0%) and 7 of the last 8. The pass hangs on one quarter: 30 would fail, three wins are by under a point, and three reasonable readings of the data give 30. Since 2024 it won 9 of 11. Same mechanism as the commercial jet test, so not independent evidence.",
})

# Atlas Honda and Labrador Iron Ore Royalty, tested side by side (studies/c_atlas_honda, c_labrador), 23 Dec 2026; ideas 4 and 5 of the 22 Dec idea run. Each checked by one independent reviewer.
NEW_ROWS += [
    R("Autos & machinery", "Atlas Honda", "ATLH, Pakistan Stock Exchange",
      "Quarterly net sales (PKR 80,171m in July to September 2026)",
      "PAMA's monthly count of the company's own motorcycle sales, times last quarter's sales per motorcycle.",
      "PAMA monthly production and sales of vehicles",
      "The company makes every Honda motorcycle in the count, and about nine tenths of its sales are motorcycles; units swing more than price.",
      "The board approves the accounts about 30 days after the quarter; no earlier sales figure found.",
      "11 to 19 days, usually 17 (assumes PAMA posts on the 12th; measured once)",
      "About 90% of sales (the rest is mainly spare parts, 9 to 10% in 2016 to 2019)",
      "Monthly counts from July 2007; sales from 2014", "45 scored (29 outside 2020 to 2023)", "Monthly",
      "Price rises are missed for a quarter: 11% too low in January to March 2019, and too low in all nine quarters from late 2021 to 2023. PAMA's posting dates and first prints are unmeasured.",
      "PAMA: robots allow it, no stated limits found (unverified). Atlas Honda's own site: robots allow its reports, disclaimer does not forbid scripts.",
      (3, 5, 5, 4, 5),
      "https://pama.org.pk/monthly-production-sales-of-vehicles/ ; see studies/c_atlas_honda/extraction/atlas_reported.csv for the report behind each quarter"),
    R("Iron ore royalties", "Labrador Iron Ore Royalty", "LIF, Toronto Stock Exchange",
      "Quarterly revenue (C$40.6m in July to September 2026)",
      "Three crossed: the mine's pellet and concentrate tonnes sold (Rio Tinto), Vale's realised pellet and fines prices, and the US/Canadian dollar rate, moved forward from last quarter's revenue.",
      "Rio Tinto quarterly operations review; Vale production and sales report; World Bank Pink Sheet",
      "Labrador is paid 7% of what the mine sells plus 10 cents a tonne, so tonnes times price times the dollar should move its revenue one for one.",
      "Labrador repeats Rio Tinto's tonnes on the same day but not its revenue; results follow 5 to 10 weeks after the quarter.",
      "3 to 43, usually about 14 (Vale's price); at least 13 with the World Bank's price",
      "About 99% of revenue",
      "Tonnes by product from 2018; Vale prices from 2014; revenue from 2017 here", "28 scored (14 outside 2020 to 2023)", "Quarterly",
      "Few quarters. Misses of 19% and 34% when Labrador's price per tonne jumped without explanation in late 2024. Vale's price is not this mine's price; since 2024 tonnes alone do as well.",
      "Labrador's own site forbids copying, so its figures were read through Quartr with the owner's permission and from search text. Rio Tinto asks for acknowledgement.",
      (3, 5, 3, 3, 3),
      "https://www.riotinto.com/en/news/releases/2026/rio-tinto-releases-third-quarter-2026-production-results ; see studies/c_labrador/extraction/ for the document behind each figure"),
]
TEST_RESULT.update({
    "Atlas Honda": _ct("c_atlas_honda") + "build with caution, close to worth building (one independent reviewer). PAMA's monthly count of the company's motorcycles, times last quarter's sales per motorcycle, beat 'same quarter a year ago times latest growth' in 22 of 29 quarters outside 2020 to 2023 (miss 1.5% against 5.7%) and 6 of the last 8, usually 17 days before results. It meets every bar but one with nothing to spare (4 of the 5 unseen quarters in the last 8, 4 needed), and our protocol holds such results at caution. It misses price rises for a quarter.",
    "Labrador Iron Ore Royalty": _ct("c_labrador") + "build with caution (one independent reviewer). The mine's tonnes from Rio Tinto, times Vale's prices, times the US/Canadian dollar, beat 'same as last quarter' in 13 of 14 quarters outside 2020 to 2023 (miss 8.6% against 16.5%) and all of the last 8. Held at caution because the idea scout had already seen Labrador's revenue for every quarter since 2023, leaving 3 unseen quarters, of which it won 2. Two misses were 19% and 34%. The World Bank's iron ore price in place of Vale's did about as well (12 of 14) and is available earlier.",
})

# China Shenhua, China Coal, Suzuki and the three Mexican airport companies, tested side by side (studies/c_china_coal, c_suzuki, c_mexico_airports), 23 Dec 2026. Reviewed by two independent reviewers.
NEW_ROWS += [
    R("Coal mining", "China Shenhua Energy", "1088, Hong Kong Exchange; 601088, Shanghai",
      "Quarterly group revenue (RMB 106,693m in July to September 2026)",
      "Shenhua's own monthly tonnes of coal and electricity sold, weighted by last year's average prices, moved on from last quarter's revenue.",
      "HKEXnews (Hong Kong); World Bank Pink Sheet",
      "Coal and electricity are most of what it sells, so tonnes and kilowatt-hours at known prices should move revenue about one for one.",
      "Volumes are its own notice, about two weeks after quarter end; revenue follows with the results. No profit alert was found to give revenue earlier.",
      "4 to 73 days, usually about 14 (measured)",
      "Most of revenue (coal and electricity; exact share not measured)",
      "Monthly volumes from 2009; revenue from 2009 here", "63 scored (47 outside 2020 to 2023)", "Monthly",
      "Passes by one win. Prices are held at last year's level, so jumps in coal prices are missed; the March 2026 takeover broke the comparison (41% miss).",
      "HKEXnews terms forbid scripts without permission; the owner reports permission from HKEX for academic research. Volume tables are not republished.",
      (4, 4, 4, 3, 4),
      "https://www.hkexnews.hk/ ; see studies/c_china_coal/results.md"),
    R("Coal mining", "China Coal Energy", "1898, Hong Kong Exchange; 601898, Shanghai",
      "Quarterly group revenue (RMB 42,500m in July to September 2026)",
      "China Coal's own monthly tonnes of coal and chemicals sold, weighted by last year's average prices, moved on from last quarter's revenue.",
      "HKEXnews (Hong Kong); World Bank Pink Sheet",
      "Coal sales are most of what it sells, so tonnes at known prices should move revenue.",
      "Volumes are its own notice, about two weeks after quarter end; revenue follows with the results.",
      "7 to 73 days, usually about 22 (measured)",
      "Most of revenue (coal and chemicals; exact share not measured)",
      "Monthly volumes from 2009; revenue from 2010 with a gap in 2011 to 2013", "54 scored (38 outside 2020 to 2023)", "Monthly",
      "Prices are held at last year's level; traded coal swings from quarter to quarter.",
      "HKEXnews terms forbid scripts without permission; the owner reports permission from HKEX for academic research. Volume tables are not republished.",
      (3, 4, 4, 3, 4),
      "https://www.hkexnews.hk/ ; see studies/c_china_coal/results.md"),
    R("Autos & machinery", "Suzuki Motor", "7269, Tokyo Stock Exchange",
      "Quarterly group revenue (JPY 1,713bn in July to September 2026)",
      "Three crossed: cars sold in Japan, cars built abroad plus exported, and the rupee, euro and dollar against the yen, applied to last quarter's revenue split.",
      "Suzuki monthly production, sales and export notices; ECB Data Portal",
      "Cars are most of revenue and India is the largest market, so car counts and the rupee should move revenue.",
      "The notice for the quarter's last month comes out 3 to 28 days before results; no earlier revenue figure found.",
      "3 to 28 days, usually about 8 (measured)",
      "About nine tenths of revenue (cars)",
      "Monthly counts from 2016; revenue split from April 2015", "42 scored (26 outside 2020 to 2023)", "Monthly",
      "Cars built are not cars sold: stock swings in India cause misses of 5 to 9%. Prices and model mix are ignored.",
      "globalsuzuki.com allows copying for personal use only; its tables are not republished.",
      (3, 4, 4, 2, 5),
      "https://www.globalsuzuki.com/globalnews/ ; see studies/c_suzuki/results.md"),
    R("Airports", "OMA (Mexican airports)", "OMAB, Mexican Stock Exchange; OMAB, Nasdaq",
      "Quarterly aeronautical revenue",
      "Passengers this quarter against a year ago, last quarter's change in revenue per passenger, and the peso-dollar rate for international passengers.",
      "Mexican airport groups' monthly passenger traffic; ECB Data Portal",
      "Airport charges are paid per passenger, and price rises show up in revenue per passenger a quarter earlier.",
      "Traffic reports come out in the first days of each month; results 3 to 5 weeks after the quarter.",
      "At least 15 days (some traffic dates assumed)",
      "Aeronautical revenue is the largest part of revenue (exact share not measured)",
      "Quarterly from 2021 here", "18 scored (11 outside 2020 to 2023)", "Monthly",
      "Only 11 quarters outside 2020 to 2023; re-score due after the February 2027 results.",
      "Site terms bar republishing; figures read through Quartr with the owner's permission.",
      (3, 4, 4, 2, 4),
      "https://web.quartr.com/m/sources/s85077169429 ; see studies/c_mexico_airports/reported.csv for the document behind each quarter"),
    R("Airports", "GAP (Mexican airports)", "GAPB, Mexican Stock Exchange; PAC, NYSE",
      "Quarterly aeronautical revenue of its Mexican airports",
      "Passengers this quarter against a year ago, last quarter's change in revenue per passenger, and the peso-dollar rate for international passengers.",
      "Mexican airport groups' monthly passenger traffic; ECB Data Portal",
      "Airport charges are paid per passenger, and price rises show up in revenue per passenger a quarter earlier.",
      "Traffic reports come out in the first days of each month; results 3 to 5 weeks after the quarter.",
      "7 days at the shortest (measured)",
      "Mexican aeronautical revenue is the largest part of revenue (exact share not measured)",
      "Quarterly from 2021 here", "18 scored (11 outside 2020 to 2023)", "Monthly",
      "Only 11 quarters outside 2020 to 2023; the Mexican figure is worked out from printed changes, because the printed total includes Jamaica.",
      "Site terms allow personal use only, and robots rules bar the traffic files; figures read through Quartr with the owner's permission.",
      (3, 3, 4, 2, 4),
      "https://web.quartr.com/m/sources/s74141541098 ; see studies/c_mexico_airports/reported.csv for the document behind each quarter"),
    R("Airports", "ASUR (Mexican airports)", "ASURB, Mexican Stock Exchange; ASR, NYSE",
      "Quarterly aeronautical revenue of its Mexican airports",
      "Passengers this quarter against a year ago, last quarter's change in revenue per passenger, and the peso-dollar rate for international passengers.",
      "Mexican airport groups' monthly passenger traffic; ECB Data Portal",
      "Airport charges are paid per passenger, and price rises show up in revenue per passenger a quarter earlier.",
      "Traffic reports come out in the first days of each month; results 3 to 5 weeks after the quarter.",
      "At least 15 days (traffic dates assumed)",
      "Mexican airports only; the group also runs airports in Puerto Rico and Colombia (share not measured)",
      "Quarterly from 2021 here", "18 scored (11 outside 2020 to 2023)", "Monthly",
      "Price changes in January break the method: won only 3 of 11.",
      "Site terms allow personal use only; figures read through Quartr with the owner's permission.",
      (2, 3, 4, 2, 4),
      "https://web.quartr.com/m/sources/s70221225591 ; see studies/c_mexico_airports/reported.csv for the document behind each quarter"),
]
_air = "The three companies together won 18 of 33. A re-score with the October to December 2026 results is scheduled for 26 February 2027."
TEST_RESULT.update({
    "China Shenhua Energy": _ct("c_china_coal") + "build with caution, close to worth building (one independent reviewer). Its own monthly coal and electricity volumes at last year's prices beat 'same quarter a year ago times latest growth' in 33 of 47 quarters outside 2020 to 2023 (70.2%, miss 5.0% against 10.4%) and 7 of the last 8, usually two weeks before results. It meets every bar fixed in advance, but by one win, and leaving out either of two doubtful quarters would fail it, so it is held at caution. That is a judgement made after the result.",
    "China Coal Energy": _ct("c_china_coal") + "build with caution (one independent reviewer). The method tested on Shenhua, unchanged, beat 'same as last quarter' in 22 of 38 quarters outside 2020 to 2023 (58%, miss 8.1% against 11.0%) and 5 of the last 8.",
    "Suzuki Motor": _ct("c_suzuki") + "build with caution (one independent reviewer). Monthly car counts and exchange rates beat 'same quarter a year ago times latest growth' in 15 of 26 quarters outside 2020 to 2023 (58%, miss 3.5% against 6.7%) and 5 of the last 8, usually 8 days before results. A first score of 13 of 18 left out eight early quarters; the reviewer found them.",
    "OMA (Mexican airports)": _ct("c_mexico_airports") + "too few quarters (one independent reviewer). Won 8 of 11 quarters outside 2020 to 2023 (miss 2.3% against 4.5%) and 6 of the last 8; 12 quarters are needed. " + _air,
    "GAP (Mexican airports)": _ct("c_mexico_airports") + "too few quarters (one independent reviewer). Won 7 of 11 quarters outside 2020 to 2023 (miss 4.3% against 7.0%) and 5 of the last 8; 12 quarters are needed, and caution is the best it can reach. " + _air,
    "ASUR (Mexican airports)": _ct("c_mexico_airports") + "too few quarters (one independent reviewer), and losing so far. Won 3 of 11 quarters outside 2020 to 2023 (miss 6.5% against 5.3%) and 2 of the last 8. " + _air,
})

# Great Wall Motor, China Southern and BYD, tested side by side (studies/c_hk_trio), 23 Dec 2026. One independent reviewer.
_HK = "HKEXnews terms forbid scripts without permission; the owner reports permission from HKEX for academic research. Volume tables are not republished."
_HKU = "https://www.hkexnews.hk/ ; see studies/c_hk_trio/results.md"
NEW_ROWS += [
    R("Autos & machinery", "Great Wall Motor", "2333, Hong Kong Exchange; 601633, Shanghai",
      "Quarterly group revenue (RMB 57,767m in July to September 2026)",
      "Great Wall's own monthly count of vehicles sold: last quarter's revenue times the change in vehicles sold.",
      "HKEXnews (Hong Kong)",
      "Vehicles are most of what it sells, so the count should move revenue about one for one.",
      "Vehicle counts are its own notice, 1 to 11 days after quarter end; revenue follows with preliminary data, a profit alert or the results.",
      "4 to 86 days, usually about 17 (measured)",
      "Most of revenue (vehicles; exact share not measured)",
      "Monthly counts from May 2013; revenue from 2011 here", "52 scored (36 outside 2020 to 2023)", "Monthly",
      "Meets every bar but with exactly 5 of the last 8. Prices and model mix are ignored (17% too high in July to September 2018).",
      _HK, (3, 4, 4, 3, 5), _HKU),
    R("Airlines", "China Southern Airlines", "1055, Hong Kong Exchange; 600029, Shanghai",
      "Quarterly group revenue (RMB 52,533m in July to September 2026)",
      "Its own monthly passenger and cargo traffic, weighted by last year's average fares, on the same quarter a year ago, with last quarter's change in fares carried on.",
      "HKEXnews (Hong Kong); World Bank Pink Sheet",
      "Passenger and cargo traffic earn almost all of its revenue, so traffic at known fares should move revenue.",
      "Traffic is its own notice, about two weeks after quarter end; revenue follows with the results.",
      "11 to 75 days, usually about 30 (measured)",
      "About 95% of revenue (traffic revenue, 2025)",
      "Monthly traffic from January 2016; revenue from 2014 here", "42 scored (26 outside 2020 to 2023)", "Monthly",
      "Fare changes are assumed to carry on; 13% too high in July to September 2026. The edge has faded in the last 8 quarters.",
      _HK, (4, 5, 4, 3, 4), _HKU),
    R("Electric cars", "BYD (group revenue)", "1211, Hong Kong Exchange; 002594, Shenzhen",
      "Quarterly group revenue (RMB 221,488m in July to September 2026)",
      "BYD's own monthly count of vehicles sold, applied to the car share of last quarter's revenue; the rest is held level.",
      "HKEXnews (Hong Kong)",
      "Cars are about four fifths of revenue, so the count should move most of it.",
      "Vehicle counts are its own notice, 1 to 10 days after quarter end; revenue follows with the results.",
      "19 to 85 days, usually about 29 (measured)",
      "About 80% of revenue (cars and batteries, first half of 2026)",
      "Monthly counts from January 2018; revenue from 2016 here", "34 scored (18 outside 2020 to 2023)", "Monthly",
      "Price cuts and model mix are ignored (17% too high in January to March 2025). Only 18 quarters outside 2020 to 2023.",
      _HK, (4, 4, 3, 3, 5), _HKU),
]
TEST_RESULT.update({
    "Great Wall Motor": _ct("c_hk_trio") + "build with caution, close to worth building (one independent reviewer). Its own monthly vehicle counts beat 'same quarter a year ago times latest growth' in 27 of 36 quarters outside 2020 to 2023 (75%, miss 4.8% against 12.2%) and 5 of the last 8, usually 17 days before revenue. It meets every bar, but one fewer win in the last 8 would fail it, and a rule fixed in advance holds such a pass at caution.",
    "China Southern Airlines": _ct("c_hk_trio") + "build with caution (one independent reviewer). Its own monthly traffic at last year's fares beat 'same quarter a year ago times latest growth' in 18 of 26 quarters outside 2020 to 2023 (69%, miss 2.7% against 6.9%) and 5 of the last 8, but in the last 8 its average miss was the larger one (5.0% against 4.8%). A fuel-price line changed almost nothing.",
    "BYD (group revenue)": _ct("c_hk_trio") + "build with caution (one independent reviewer). Its own monthly vehicle counts on the car share of revenue beat 'same quarter a year ago times latest growth' in 11 of 18 quarters outside 2020 to 2023 (61%, miss 6.2% against 10.8%) and 5 of the last 8.",
})

# Geely, China Eastern, Air China and Cathay Pacific, tested side by side (studies/c_hk_four), 23 Dec 2026. One independent reviewer.
_HKF = "https://www.hkexnews.hk/ ; see studies/c_hk_four/results.md"
_AIR = "Passenger and cargo traffic earn almost all of its revenue, so traffic at known fares should move revenue."
_AIRS = "Its own monthly passenger and cargo traffic, weighted by last year's average fares, on the same period a year ago, with last period's change in fares carried on."
NEW_ROWS += [
    R("Autos & machinery", "Geely Automobile", "0175, Hong Kong Exchange",
      "Quarterly group revenue (RMB 98,964m in July to September 2026)",
      "Geely's own monthly count of vehicles sold, without its joint-venture brands: last period's revenue times the change in vehicles sold.",
      "HKEXnews (Hong Kong)",
      "Vehicles are about nine tenths of what it sells, so the count should move revenue about one for one.",
      "Vehicle counts are its own notice, usually within 10 days of period end; revenue follows with the results.",
      "28 to 84 days, usually about 47 (measured)",
      "About 90% of revenue (vehicles and related services, 2025)",
      "Year-to-date counts from December 2009; revenue from 2008 here", "38 scored (30 outside 2020 to 2023); half-years to 2023, quarters since", "Monthly",
      "Prices and model mix are ignored (18% too high in January to March 2025). In the last 8 periods it did no better than 'a year ago times latest growth'.",
      _HK, (4, 5, 4, 3, 5), _HKF),
    R("Airlines", "China Eastern Airlines", "0670, Hong Kong Exchange; 600115, Shanghai",
      "Quarterly group revenue (RMB 42,832m in July to September 2026)", _AIRS, "HKEXnews (Hong Kong)", _AIR,
      "Traffic is its own notice, about two weeks after quarter end; revenue follows with the results.",
      "9 to 76 days, usually about 29 (measured)", "About 96% of revenue (traffic revenue, 2025)",
      "Monthly traffic from January 2016; revenue from 2014 here", "42 scored (26 outside 2020 to 2023)", "Monthly",
      "Fare changes are assumed to carry on; 11% too high in July to September 2026. Shares its market with Air China and China Southern.",
      _HK, (4, 5, 4, 3, 4), _HKF),
    R("Airlines", "Air China", "0753, Hong Kong Exchange; 601111, Shanghai",
      "Quarterly group revenue (RMB 51,695m in July to September 2026)", _AIRS, "HKEXnews (Hong Kong)", _AIR,
      "Traffic is its own notice, about two weeks after quarter end; revenue follows with the results.",
      "4 to 76 days, usually about 30 (measured)", "About 95% of revenue (traffic revenue, 2025)",
      "Monthly traffic from January 2016; revenue from 2014 here", "42 scored (26 outside 2020 to 2023)", "Monthly",
      "Fare changes are assumed to carry on; 14% too high in July to September 2026. Dropped its freight airline in 2019 and added Shandong Airlines in 2023.",
      _HK, (4, 5, 4, 3, 4), _HKF),
    R("Airlines", "Cathay Pacific Airways", "0293, Hong Kong Exchange",
      "Half-year group revenue (HK$68,061m in January to June 2026)", _AIRS, "HKEXnews (Hong Kong)", _AIR,
      "Traffic is its own notice, about three weeks after the half-year ends; revenue follows with the results.",
      "14 to 62 days, usually about 36 (measured)", "About 91% of revenue (passenger and cargo services of the group, 2025)",
      "Monthly traffic from December 2012; revenue from 2010 here", "27 half-years scored (19 outside 2020 to 2023)", "Monthly",
      "Group revenue includes HK Express and Air Hong Kong, which are not in the traffic used. Fares moved the other way too often.",
      _HK, (4, 5, 3, 3, 4), _HKF),
]
TEST_RESULT.update({
    "Geely Automobile": _ct("c_hk_four") + "worth building (one independent reviewer). Its own vehicle counts beat 'same as last period' in 25 of 30 periods outside 2020 to 2023 (83%, miss 5.8% against 12.4%) and 7 of the last 8, usually 47 days before revenue. Warning: against 'a year ago times latest growth' it wins 22 of 30 overall but only 3 of the last 8.",
    "China Eastern Airlines": _ct("c_hk_four") + "build with caution (one independent reviewer). It beat 'same quarter a year ago', the rival its frozen rule picked, in 23 of 26 quarters outside 2020 to 2023 and 6 of the last 8. But that pick hung on one quarter of 2024; against 'a year ago times latest growth', harder on the scored quarters, it won 16 of 26 (62%, miss 3.4% against 7.4%) and 3 of the last 8.",
    "Air China": _ct("c_hk_four") + "build with caution (one independent reviewer). Its own monthly traffic at last year's fares beat 'same quarter a year ago' in 17 of 26 quarters outside 2020 to 2023 (65%, miss 5.1% against 7.3%) and 5 of the last 8.",
    "Cathay Pacific Airways": _ct("c_hk_four") + "skip (one independent reviewer). Its own monthly traffic at last year's fares beat 'a year ago times latest growth' in only 8 of 19 half-years outside 2020 to 2023 (miss 5.8% against 6.8%) and 3 of the last 8.",
})

# Dom Development, TVS Motor and Hypoport, tested side by side (studies/c_dom_tvs_hypoport), 24 Dec 2026. One independent reviewer.
NEW_ROWS += [
    R("Homebuilding", "Dom Development", "DOM, Warsaw Stock Exchange",
      "Quarterly group revenue (PLN 961m in July to September 2026)",
      "Two crossed: flats handed over, times average revenue per flat of the last four quarters, times the rise in Polish flat prices one to two years earlier.",
      "Dom Development quarterly flat handover notices; Eurostat database",
      "Revenue is booked when a flat is handed over, so the count moves revenue almost one for one.",
      "The count is its own notice, usually within two weeks of quarter end; no earlier revenue figure found.",
      "16 to 69 days, usually about 47 (measured)",
      "Nearly all of revenue (flats; exact share not measured)",
      "Flats handed over from 2013 and revenue from 2012 here", "47 scored (31 outside 2020 to 2023)", "Quarterly",
      "Blocks sold to investors distort the average (26% too high in October to December 2024). The price term adds nothing. Simple forecasts are weak because handovers are lumpy.",
      "None found on the company's site. Poland's central bank refused our script, so Eurostat's price index is used.",
      (5, 5, 5, 4, 4),
      "https://inwestor.domd.pl/ ; see studies/c_dom_tvs_hypoport/results.md"),
    R("Motorcycles", "TVS Motor", "TVSMOTOR, National Stock Exchange of India; 532343, BSE",
      "Quarterly revenue of the parent company (Rs 17,103 crore in July to September 2026)",
      "Three crossed: petrol two-wheelers, electric scooters and three-wheelers sold at home and abroad (weighted by rough price), times last quarter's revenue per weighted unit, with exports moved by the rupee.",
      "TVS Motor monthly sales releases (India); ECB Data Portal",
      "Vehicles are most of what it sells, so units at last quarter's revenue per unit should give revenue.",
      "Monthly counts are its own notice, usually on the 1st; results follow three to five weeks later. No earlier revenue figure found.",
      "16 to 55 days, usually about 27 (measured)",
      "Most of revenue (vehicles; exact share not measured)",
      "Monthly units from 2013 and revenue from 2012 here", "47 scored (31 outside 2020 to 2023)", "Monthly",
      "Runs low: 7 of the last 8 forecasts were under the result. Nine months lack their own release and use the next year's year-ago figures, one of them from press copies. Much of the skill is plain unit volume.",
      "None found: the disclaimer has no rule against scripts that we could find.",
      (4, 5, 5, 4, 4),
      "https://www.tvsmotor.com/ ; see studies/c_dom_tvs_hypoport/results.md"),
    R("Mortgage platform", "Hypoport", "HYQ, Frankfurt Stock Exchange",
      "Quarterly group revenue (EUR 160m in July to September 2026)",
      "Mortgage volume on its Europace platform: last quarter's revenue, with the part paid on mortgages moved by the change in volume.",
      "Hypoport quarterly volume releases (Germany)",
      "The platform and its brokers are paid a share of the loans arranged, so volume should move that part of revenue.",
      "Volumes are its own release, two to three weeks after quarter end; an expected revenue figure usually follows a week or two later.",
      "0 to 54 days, usually about 12 (measured)",
      "About three quarters of revenue (mortgage segments)",
      "Volumes and revenue from 2012 here", "49 scored (33 outside 2020 to 2023)", "Quarterly",
      "No edge before 2020 (10 of 24); all of its strength is nine quarters since 2024. Revenue counting changed in 2025. Its 2026 notices give gross profit about two weeks before revenue.",
      "None found on the company's site.",
      (3, 4, 5, 4, 4),
      "https://www.hypoport.de/presse/ ; see studies/c_dom_tvs_hypoport/results.md"),
]
TEST_RESULT.update({
    "Dom Development": _ct("c_dom_tvs_hypoport") + "worth building (one independent reviewer). Flats handed over, at recent revenue per flat, beat 'same quarter a year ago' in 28 of 31 quarters outside 2020 to 2023 (90%, miss 8.0% against 31.0%) and 6 of the last 8, usually 47 days before revenue. The price term adds nothing: 29 of 31 without it. Simple forecasts are weak here because handovers are lumpy.",
    "TVS Motor": _ct("c_dom_tvs_hypoport") + "worth building (one independent reviewer). Its own monthly units, at last quarter's revenue per weighted unit, beat 'same quarter a year ago times latest growth' in 25 of 31 quarters outside 2020 to 2023 (81%, miss 1.7% against 6.4%) and 8 of the last 8, usually 27 days before revenue. Plain unit counts pass too (22 of 31).",
    "Hypoport": _ct("c_dom_tvs_hypoport") + "build with caution (one independent reviewer). Its own mortgage volumes beat 'same as last quarter' in 19 of 33 quarters outside 2020 to 2023 (58%, miss 4.8% against 6.6%): 10 of 24 before 2020, but all nine scored since 2024.",
})

# Hydro One, Cross-Harbour and Tan Chong Motor, tested side by side, 24 Dec 2026. One independent reviewer for all three.
NEW_ROWS += [
    R("Electricity grid", "Hydro One", "H, Toronto Stock Exchange",
      "Quarterly transmission revenue (C$732m in July to September 2026)",
      "Two crossed: the highest hour of Ontario power demand in each month, times the published transmission rate and Hydro One's share of it, against the same quarter last year.",
      "IESO hourly demand (Ontario)",
      "Grid customers pay an approved rate for each month's peak demand, and both are public.",
      "Demand files are updated daily; no earlier revenue figure found.",
      "31 to 53 days, usually about 38 (assumes the file was always this quick)",
      "Over half of revenue after power bought for customers (one quarter checked)",
      "Hourly demand from 2002; revenue and rates from 2015 here", "39 scored (23 outside 2020 to 2023)", "Quarterly",
      "Accounting moves the figure as much as demand: profit shared with customers in fourth quarters, back-dated rate decisions.",
      "The energy board's sites timed out; rate orders were read on the company's site, whose terms allow one personal copy, so tables stay local.",
      (4, 4, 4, 5, 4),
      "https://reports-public.ieso.ca/public/Demand/ ; see studies/c_hydro_one/results.md"),
    R("Driving schools", "Cross-Harbour (Holdings)", "0032, Hong Kong Stock Exchange",
      "Half-year driving school fees (HK$365.8m in January to June 2026)",
      "Driving tests held at the company's own schools, weighted by type, times average fees per test over the last two halves.",
      "Hong Kong monthly traffic and transport digest",
      "Fees are booked as lessons are given, and a test ends the course.",
      "Counts come out about two months after the month; none of 17 profit notices mentions school fees.",
      "Usually about 22 days, shortest 17 (measured from 2020, assumed before)",
      "About 84% of revenue (one half checked)",
      "Tests by month from 2013; fees from 2012", "25 half-years scored (17 outside 2020 to 2023)", "Half-yearly",
      "Fees move only 5% or 6% a half, less than the noise in fees per test. Forecasts run low because they lag fee rises.",
      "The Transport Department's own site forbids copying; use the open data site only. Company documents from HKEXnews (owner-reported permission).",
      (4, 3, 4, 4, 3),
      "https://data.gov.hk/en-data/dataset/hk-td-tis_17-monthly-traffic-and-transport-digest-csv ; see studies/c_cross_harbour/results.md"),
    R("Car distribution", "Tan Chong Motor", "4405, Bursa Malaysia",
      "Quarterly group revenue (RM457.3m in July to September 2026)",
      "Nissan and sister-brand cars registered in Malaysia, weighted by rough price, moving three quarters of last quarter's revenue.",
      "Malaysia car registrations (data.gov.my)",
      "It is Nissan's seller in Malaysia, and the state counts each car sold.",
      "The file comes out about ten days after the month; no early company figure found in 68 broker notes.",
      "24 to 80 days, usually about 47 (results dates assumed from broker notes)",
      "Cars are about nine tenths of revenue (broker reports)",
      "Registrations from 2011 and revenue from 2013 here", "47 scored (31 outside 2020 to 2023)", "Monthly",
      "Nissan sales have collapsed while other income held up: only 3 of the last 8 won.",
      "The company's site bars copying, so revenue comes from a broker's public reviews and is unchecked against company reports.",
      (3, 5, 4, 4, 3),
      "https://data.gov.my/data-catalogue/registration_transactions_car ; see studies/c_tan_chong_motor/results.md"),
]
TEST_RESULT.update({
    "Hydro One": _ct("c_hydro_one") + "build with caution (one independent reviewer). Ontario's monthly peak demand times the published rate beat 'same quarter last year times the public rate change' in 14 of 23 quarters outside 2020 to 2023 (61%, miss 4.1% against 5.7%) and 5 of the last 8, usually 38 days before revenue. Accounting items move the figure as much as demand does.",
    "Cross-Harbour (Holdings)": _ct("c_cross_harbour") + "skip, one win short of caution (one independent reviewer). Driving tests held at its schools beat 'same as last half' in only 8 of 17 half-years outside 2020 to 2023 (47%, miss 4.7% against 5.7%). It won 4 of 5 since 2024, too few to rely on.",
    "Tan Chong Motor": _ct("c_tan_chong_motor") + "build with caution (one independent reviewer). Registrations of its cars beat 'same as last quarter' in 18 of 31 quarters outside 2020 to 2023 (58%, miss 6.5% against 10.0%), but only 3 of the last 8 (7.3% against 5.3%), as Nissan sales shrank and other income mattered more.",
})

# Chubu Suisan, DH Group and Pakistan State Oil, tested side by side, 24 Dec 2026. One independent reviewer for all three.
NEW_ROWS += [
    R("Fish wholesaling", "Chubu Suisan", "8145, Nagoya Stock Exchange",
      "Quarterly net sales (9.79bn yen in April to June 2026)",
      "Yen of fish the company sold in Nagoya's city market over the quarter, times last year's ratio of reported sales to that count.",
      "Nagoya city fish market sales by wholesaler",
      "The city counts this one company's sales by name, and fish wholesaling is its main business.",
      "Tables come out one to two weeks after the month; no earlier sales figure in most quarters.",
      "Usually about 19 days, shortest 12 (publication dates assumed for 40 of 44 quarters)",
      "Nearly all of sales",
      "City tables from 2003; company figures from 2014", "44 scored (28 outside 2020 to 2023)", "Monthly",
      "Sales move under 3% a year, and the link to the city's count drifts by 3% to 5% a year.",
      "The city allows private use only, so its tables stay local and only results are published.",
      (3, 4, 4, 4, 3),
      "https://www.city.nagoya.jp/kurashi/shisetsu/1037173/1016131/1034822/1016141/1034825/index.html ; see studies/c_chubu_suisan/results.md"),
    R("Mortgage and property broking", "DH Group (formerly Duna House)", "DUNAHOUSE, Budapest Stock Exchange",
      "Quarterly services revenue (loan broking plus property services, without flats it builds)",
      "Its own loans arranged by country and its agents' commission, growing last quarter's revenue line by line.",
      "DH Group quarterly loan and commission notices (Hungary, Poland, Italy)",
      "It is paid a commission on each loan and home sale, and prints both early.",
      "Notices come a few days after the quarter; yearly forecasts give profit only.",
      "43 days or more, usually about 51",
      "Services are all revenue except flats it builds",
      "Notices and reports from 2017 here", "34 scored (19 outside 2020 to 2023)", "Quarterly",
      "Revenue has grown smoothly lately, so 'a year ago times latest growth' is hard to beat. Forecasts run low at year end.",
      "The Budapest exchange's site was down; everything comes from the company's own site.",
      (4, 4, 4, 4, 4),
      "https://dh.group/kozzetetelek ; see studies/c_dh_group/results.md"),
    R("Fuel retail", "Pakistan State Oil", "PSO, Pakistan Stock Exchange",
      "Quarterly petroleum sales (Rs 812bn in July to September 2026), parent company, without imported gas",
      "Two crossed: its own monthly tonnes sold, times the state's pump prices without sales tax, moved on from last quarter.",
      "Pakistan fuel sales by company (Mettis Global, quoting the oil companies' council); ek litre Pakistan pump prices",
      "Fuel sales are tonnes times a price the state sets, and both are public within days.",
      "The last month's tonnes are usually in the news within days of the quarter's end.",
      "22 to 85 days, usually about 27",
      "About 69% of total net sales in July to September 2025",
      "Monthly tonnes by company from late 2023; patchy before", "9 forecast on time, at most 11 (none in 2020 to 2023)", "Monthly",
      "Close to a sum anyone can do; brokers may already print it. It leaves out imported gas, so it is not the headline figure.",
      "The news sites' robots files allow scripts but no terms page was found.",
      (5, 5, 5, 2, 3),
      "https://eklitre.pk/data/ ; https://mettisglobal.news/ ; see studies/c_pso/results.md"),
]
TEST_RESULT.update({
    "Chubu Suisan": _ct("c_chubu_suisan") + "skip (one independent reviewer). The city's count of its fish sales, times last year's ratio, beat the average of the same quarter one and two years ago in only 14 of 28 quarters outside 2020 to 2023 (50%, miss 2.5% against 2.5%). Sales hardly move, and the link between count and sales drifts.",
    "DH Group (formerly Duna House)": _ct("c_dh_group") + "build with caution (one independent reviewer). Its own loan and commission notices beat 'a year ago times latest growth' in 11 of 19 quarters outside 2020 to 2023 (58%, miss 3.8% against 7.1%) and 4 of the last 8, usually 51 days before results. Against 'same as last quarter' it won 14 of 19.",
    "Pakistan State Oil": _ct("c_pso") + "too few quarters, promising (one independent reviewer). Its own fuel tonnes times pump prices won all 9 quarters that could have been forecast on time (miss 0.9% against 12.3%), but 12 are needed. The first write-up counted 13 and said worth building; four of those use tonnes first printed after the forecast date.",
})

NEW_ROWS += [
    R("Gold mining", "Kinross Gold", "K, Toronto (KGC, New York)",
      "Quarterly metal sales of its Paracatu mine in Brazil (US dollars)",
      "Dollars of gold exported from the town of Paracatu in the quarter, times the last four quarters' ratio of the mine's sales to that count.",
      "Comex Stat (Brazil)",
      "One town, one gold mine, and Kinross prints sales mine by mine.",
      "No early sales figure by mine; a yearly output target for Brazil since 2023.",
      "19 to 41 days, usually about 29",
      "25% to 34% of the group",
      "Town exports from 2015 here; quarterly sales by mine from 2018", "35 scored (19 outside 2020 to 2023)", "Monthly",
      "Gold sold in a quarter is not always the gold exported in it: sales ran from 0.90 to 1.31 times exports.",
      "Free public service, no key. Only today's version of past months is available.",
      (5, 3, 4, 4, 3),
      "https://comexstat.mdic.gov.br/en/home ; see studies/c_kinross_paracatu/results.md"),
    R("Copper mining", "Lundin Mining", "LUN, Toronto and Stockholm",
      "Quarterly revenue of its Chapada mine in Brazil (US dollars)",
      "Dollars of copper ore exported from the town of Alto Horizonte in the quarter, times the last four quarters' ratio of the mine's revenue to that count.",
      "Comex Stat (Brazil)",
      "One town, one copper mine, and Lundin prints revenue mine by mine.",
      "No early revenue by mine; yearly copper guidance and, in January, last-quarter output.",
      "10 days or more, usually about 19 (publication date assumed)",
      "12% to 24% of the group",
      "Town exports from 2015 here; Lundin bought the mine in July 2019", "28 scored (12 outside 2020 to 2023)", "Monthly",
      "Customs seems to count a shipment before the company books the sale, so quarters do not line up.",
      "Free public service, no key. Only today's version of past months is available.",
      (4, 2, 3, 4, 3),
      "https://comexstat.mdic.gov.br/en/home ; see studies/c_lundin_chapada/results.md"),
    R("Home building", "Direcional Engenharia", "DIRR3, B3 (Brazil)",
      "Quarterly net revenue",
      "Two crossed: homes sold but not yet booked at the start of the quarter plus net sales in the early notice, times the share booked over the last four quarters.",
      "Direcional early operating notices (Brazil)",
      "Revenue is booked as buildings rise, so sold homes wait in a balance the company prints.",
      "The notice gives sales and launches, not revenue.",
      "16 days or more, usually about 32",
      "Nearly all of revenue",
      "Notices from 2013 checked", "47 scored (31 outside 2020 to 2023)", "Quarterly",
      "The share booked each quarter has ranged from about 17% to 44%, so a four-quarter average lags.",
      "The robots file bars the wp-content folder, which was not used.",
      (4, 5, 5, 3, 3),
      "https://ri.direcional.com.br/ ; see studies/c_direcional/results.md"),
]
TEST_RESULT.update({
    "Kinross Gold": _ct("c_kinross_paracatu") + "skip (one independent reviewer). Gold exports of the mine's town beat 'last quarter's output at the new gold price' in only 8 of 19 quarters outside 2020 to 2023 (42%), though the average miss was smaller (5.8% against 10.3%). Since 2024 the company's own yearly output target did better (3.5% against 5.4%).",
    "Lundin Mining": _ct("c_lundin_chapada") + "skip (one independent reviewer). Copper exports of the mine's town won 6 of 12 quarters outside 2020 to 2023 against 'usual tonnes at the new copper price' and missed by more (22.4% against 13.0%); 2 of the last 8.",
    "Direcional Engenharia": _ct("c_direcional") + "skip (one independent reviewer). Unbooked sales plus the early sales notice beat 'same as last quarter' in only 10 of 31 quarters outside 2020 to 2023 and missed by more (13.1% against 11.5%). A side version using last quarter's share alone did better (17 of 31, 9.6%) and is being tested afresh on MRV.",
})

NEW_ROWS += [
    R("Fuel retail", "Vibra Energia", "VBBR3, B3 (Brazil)",
      "Quarterly net revenue from fuels (without the Comerc power business)",
      "Two crossed: its own litres sold each month by product, times average prices, moved on from last quarter's revenue.",
      "ANP monthly fuel sales by distributor (Brazil); ANP weekly pump prices (Brazil)",
      "Fuel revenue is litres times price, and the regulator publishes each seller's litres.",
      "No early volume or revenue notice found.",
      "10 to 45 days, usually 12, if the regulator keeps to its timetable; as little as 1 day is proven",
      "Nearly all of revenue until 2024; fuels only from 2025",
      "Company figures from 2018; proof that the litres were public in time from 2020", "31 scored (11 counted outside 2020 to 2023)", "Monthly",
      "Close to a sum anyone can do. Fuel tax changes break the ratio, as in 2022 and 2023.",
      "The regulator's site terms allow non-profit copying with credit, but a 2021 document forbids automatic collection without permission. The owner reports permission (25 December 2026).",
      (3, 5, 2, 2, 4),
      "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/dados-abertos-movimentacao-de-derivados-de-petroleo ; see studies/c_vibra/results.md"),
    R("Home building", "MRV", "MRVE3, B3 (Brazil)",
      "Quarterly homes revenue in Brazil (without the US arm)",
      "Two crossed: homes sold but not yet booked at the start of the quarter plus net sales in the early notice, times the share booked last quarter.",
      "MRV early operating notices (Brazil)",
      "Revenue is booked as buildings rise, so sold homes wait in a balance the company prints.",
      "The notice gives sales, not revenue; yearly revenue targets for 2024 and 2025.",
      "22 days or more, usually about 29",
      "Nearly all of revenue in Brazil",
      "Notices and reports from 2014 here", "47 scored (31 outside 2020 to 2023)", "Quarterly",
      "The gain rests on two quarters, and forecasts run low.",
      "No terms page found on the investor site; its newer file server bars scripts and was not used.",
      (4, 5, 5, 3, 3),
      "https://ri.mrv.com.br/ ; see studies/c_mrv/results.md"),
    R("Silver mining", "Endeavour Silver", "EDR, Toronto (EXK, New York)",
      "Quarterly revenue (US dollars)",
      "Two crossed: ounces of silver and gold sold, from its early release, times average metal prices, times last quarter's ratio.",
      "Endeavour Silver early production releases; World Bank Pink Sheet",
      "The metal is already sold when the early release comes out.",
      "The early release gives ounces, not revenue or selling prices.",
      "20 to 60 days, usually about 28",
      "All of revenue until the Kolpa mine was bought in 2025",
      "Early releases from 2015, none opened in a permitted place", "None that count", "Quarterly",
      "First Majestic Silver is due to buy the company in the second quarter of 2027.",
      "The company's site bars our reader. Needs its permission.",
      (4, 4, 4, 1, 3),
      "https://edrsilver.com/ ; see studies/c_endeavour_silver/results.md"),
    R("Online broking", "Matsui Securities", "8628, Tokyo Stock Exchange",
      "Quarterly operating revenue",
      "Two crossed: customers' monthly share trading times last quarter's commission rate, plus margin loans times last quarter's yield.",
      "Matsui Securities monthly figures (Japan)",
      "It is paid a commission on trades and interest on loans, and posts both each month.",
      "Since January 2025 the monthly file also prints more than half of its revenue.",
      "About 24 to 28 days (unverified)",
      "Most of revenue",
      "Results papers from April 2022 on Quartr", "None scored (11 would count today)", "Monthly",
      "Its commission rate fell by about a third during 2026, and little is left to forecast.",
      "The site forbids reuse for another purpose without permission.",
      (4, 4, 2, 1, 3),
      "https://www.matsui.co.jp/ ; see studies/c_matsui/results.md"),
]
TEST_RESULT.update({
    "Vibra Energia": _ct("c_vibra") + "too few quarters, very promising (one independent reviewer). Its own litres times prices won all 11 quarters that count (miss 0.97% against 5.68%), but 12 are needed. For 4 of the 11, only the regulator's timetable shows the litres were out in time; on the 7 with a dated copy it won 6 (0.99% against 4.73%).",
    "MRV": _ct("c_mrv") + "build with caution, only just (one independent reviewer). Unbooked sales plus the early sales notice, times last quarter's share booked, beat 'a year ago times latest growth' in 18 of 31 quarters outside 2020 to 2023 (58%, miss 6.1% against 7.6%). Without the two best quarters it is nearly a tie (6.3% against 6.5%).",
    "Endeavour Silver": _ct("c_endeavour_silver") + "not testable for now (one independent reviewer). First written up as worth building (24 of 26), but none of the early releases could be opened in a place we may read, and some figures were gathered through search after a site had refused us, which breaks our access rules.",
    "Matsui Securities": _ct("c_matsui") + "not testable without permission. The site forbids reuse for another purpose without the company's consent, so no monthly figure was opened. Only 11 quarters could count today, and 12 are needed.",
})

NEW_ROWS += [
    R("Fuel retail", "Ipiranga (Ultrapar)", "UGPA3, B3 (Brazil); UGP, NYSE",
      "Quarterly net revenue of the Ipiranga fuel business",
      "Two crossed: its own litres sold each month by product, times average pump prices, moved on from last quarter's revenue.",
      "ANP monthly fuel sales by distributor (Brazil); ANP weekly pump prices (Brazil)",
      "Fuel revenue is litres times price, and the regulator publishes each seller's litres.",
      "No early volume or revenue notice found.",
      "11 to 38 days if the regulator keeps to its timetable; 1 to 30 days shown by dated pages",
      "By far the largest part of Ultrapar's revenue",
      "Quarterly releases from 2021 on Quartr", "22 scored (11 counted outside 2020 to 2023)", "Monthly",
      "Mostly the same quarters and market as Vibra, so not separate evidence.",
      "The owner reports the regulator's permission (25 December 2026). Ultrapar's own site refused our reader.",
      (3, 5, 2, 4, 4),
      "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/dados-abertos-movimentacao-de-derivados-de-petroleo ; see studies/c_ipiranga/results.md"),
    R("Autos & machinery", "Guangzhou Automobile", "2238, Hong Kong Exchange; 601238, Shanghai",
      "Quarterly group revenue (without the Honda and Toyota joint ventures)",
      "Its own-brand cars sold, from monthly notices, moved on from last quarter's revenue by the car share of revenue.",
      "Guangzhou Automobile monthly sales notices (HKEXnews)",
      "Only its own brands are in revenue, and the notice lists each car maker in the group.",
      "The notice gives cars, not revenue.",
      "14 to 85 days, depending on the quarter",
      "All of revenue; cars are 57 to 74%",
      "Notices and reports from 2012 here", "52 scored (36 outside 2020 to 2023)", "Monthly",
      "Revenue does not follow car for car, and it lost 5 of the last 8.",
      "The exchange's terms forbid scripts without permission; the owner reports permission (21 December 2026).",
      (4, 5, 5, 4, 3),
      "https://www1.hkexnews.hk/ ; see studies/c_gac/results.md"),
    R("Wind & solar power", "China Longyuan Power", "0916, Hong Kong Exchange; 001289, Shenzhen",
      "Quarterly revenue (without construction revenue that is only bookkeeping)",
      "Its own output by type, from monthly notices, times a year-ago revenue per unit of power with last quarter's drift.",
      "China Longyuan monthly output notices (HKEXnews)",
      "Nearly all revenue is power sold, and it publishes its output each month.",
      "The notice gives output, not price.",
      "14 to 81 days, usually about 28",
      "All of revenue",
      "Notices from 2011", "56 scored (40 outside 2020 to 2023)", "Monthly",
      "The price per unit of power has swung widely since 2024, and output cannot show it.",
      "The exchange's terms forbid scripts without permission; the owner reports permission (21 December 2026).",
      (4, 5, 5, 4, 3),
      "https://www1.hkexnews.hk/ ; see studies/c_longyuan/results.md"),
]
TEST_RESULT.update({
    "Ipiranga (Ultrapar)": _ct("c_ipiranga") + "too few quarters (one independent reviewer). Its own litres times prices won 9 of the 11 quarters that count (miss 1.7% against 2.7% for national litres times prices), but 12 are needed. Not separate evidence from Vibra. The regulator warned in May 2026 of errors in two of those quarters; without them it won 7 of 9.",
    "Guangzhou Automobile": _ct("c_gac") + "build with caution (one independent reviewer). Own-brand cars sold beat 'a year ago times latest growth' in 22 of 36 quarters outside 2020 to 2023 (61%, miss 9.6% against 12.2%), but only 3 of the last 8 (11.0% against 9.7%). Without its three best quarters it would be a skip.",
    "China Longyuan Power": _ct("c_longyuan") + "build with caution, a weak one (one independent reviewer). Its own power output beat 'same quarter a year ago' in 26 of 40 quarters outside 2020 to 2023 (65%, miss 7.4% against 9.1%), all thanks to 2012 to 2019. Since 2024 it won 4 of 11 and missed by more (15.8% against 10.6%).",
})

# Source check of the 11 passes (studies/SOURCE_CHECK_2026-12-25.md), 25 Dec 2026: deciding figures traced to opened documents by three independent readers.
_CK = " (source check, 25 Dec 2026)"
TEST_RESULT.update({
    "Airbus": _ct("c_airbus") + "too few quarters" + _CK + ". Deliveries beat 'same as a year ago' in 9 of the 11 quarters outside 2020 to 2023, and 12 are needed. First recorded as a pass. Airbus's site terms bar copying its files without a written agreement, so permission is needed before going on. A plain count of aircraft won 12 of 15, but was not the version named in advance.",
    "Bloomin' Brands (Outback restaurant count)": _SC + "too few quarters" + _CK + ". The count beat the hardest simple forecast, 'no change', in 10 of 11 quarters outside 2020 to 2023 (miss 0.5 restaurants against 5.2) and all of the last 8, but 12 are needed. First recorded as a pass. All reported counts confirmed. The count dropped by 12 in October 2026; the reason is not known.",
    "B&M European Value Retail (store count)": _SC + "too few quarters" + _CK + ". The count beat a four-quarter average in 8 of 10 quarters outside 2020 to 2023 (miss 2.2 stores against 6.4) and 6 of the last 8, but 12 are needed. First recorded as a pass. All reported counts confirmed; no UK count was printed for June 2023, which the first test missed.",
    "Fastned (station count)": _SC + "too few quarters" + _CK + ". The count beat 'same quarter a year ago' in 8 of 11 quarters outside 2020 to 2023 (miss 1.5 stations against 3.6) and 6 of the last 8, but 12 are needed; over all 13 quarters it won 9 (69%), just under the bar. First recorded as a pass against an easier rival. Recent misses are growing.",
    "TVS Motor": _ct("c_dom_tvs_hypoport") + "worth building (one independent reviewer; confirmed at the source check, 25 Dec 2026). Its own monthly units, at last quarter's revenue per weighted unit, beat 'same quarter a year ago times latest growth' in 23 of 29 quarters outside 2020 to 2023 (79%, miss 1.7% against 6.3%) and 8 of the last 8, usually 27 days before revenue. Two quarters of 2019 are no longer counted because one month of units was never confirmed (25 of 31 with them).",
    "SK hynix": _ct("f_korea_exporters") + "worth building (three reviewers; confirmed at the source check, 25 Dec 2026). Korea's chip export value in won times SK hynix's ratio to it last quarter, using only months already published, beat the hardest simple forecast, 'same quarter-on-quarter change', in 22 of 23 quarters outside 2020 to 2023 (miss KRW 1,223bn against 3,180bn) and 8 of the last 8, 7 to 14 days ahead lately. Cautions: the misses are mostly on the low side, export figures are revised values, and it is not confirmed that the chip part is printed on the first day.",
    "Boeing": _ct("c_boeing") + "worth building (three reviewers; confirmed at the source check, 25 Dec 2026). Deliveries by model, weighted by list price, times a four-quarter average of revenue per weighted delivery beat 'same as last quarter' in 26 of 31 quarters outside 2020 to 2023 (miss $572m against $1,998m) and 7 of the last 8, a median 15 days before results. It does not rest on list prices: plain counts win 25 of 31. Boeing gave its revenue early in two quarters of 2024.",
})
for _k in ("Airbus", "Bloomin' Brands (Outback restaurant count)", "B&M European Value Retail (store count)", "Fastned (station count)", "SK hynix", "Boeing"):  # the newer text replaces the November review's
    REVIEWED.pop(_k, None)

# COSCO SHIPPING, Chow Tai Fook, Humana, Renova (studies/c_cosco, c_chow_tai_fook, c_humana, c_renova), 25 Dec 2026; one independent reviewer each, except Renova, which was not scored.
NEW_ROWS += [
    R("Container shipping", "COSCO SHIPPING Holdings", "1919, Hong Kong Exchange; 601919, Shanghai",
      "Quarterly group revenue",
      "Last quarter's revenue moved by the growth in its subsidiary OOCL's revenue, in yuan, for the container shipping share of sales.",
      "OOIL quarterly operating updates (HKEXnews)",
      "OOCL and COSCO's own brand sail the same lanes at similar prices, and OOCL reports first.",
      "The subsidiary's own update is the early news; two yearly alerts, in 2021 and 2022, print the parent's revenue.",
      "0 to 79 days, median about 28; at least 10 since mid-2021",
      "Container shipping is 94 to 98% of revenue since 2016",
      "Notices and results from 2014 here", "44 scored (28 outside 2020 to 2023)", "Quarterly",
      "Investors may already use the notice, and forecasts just 1% lower would miss the bar.",
      "The exchange's terms forbid scripts without permission; the owner reports permission (21 December 2026).",
      (4, 5, 5, 4, 4),
      "https://www1.hkexnews.hk/ ; see studies/c_cosco/results.md"),
    R("Jewellery retail", "Chow Tai Fook Jewellery", "1929, Hong Kong Exchange",
      "Half-year group revenue",
      "Year-ago revenue by region times its own quarterly shop-sales growth, adjusted for the yuan and sales tax.",
      "Chow Tai Fook quarterly shop-sales updates (HKEXnews)",
      "Revenue follows sales in its own and franchised shops, and it prints their growth each quarter.",
      "In two counted halves the update itself also gave revenue or a range.",
      "33 to 69 days, median 47",
      "All of revenue",
      "Updates from 2013 on HKEXnews", "27 half-years scored (16 outside 2020 to 2023)", "Quarterly",
      "The update nearly gives the answer to every reader.",
      "The exchange's terms forbid scripts without permission; the owner reports permission (21 December 2026).",
      (5, 5, 4, 4, 4),
      "https://www1.hkexnews.hk/ ; see studies/c_chow_tai_fook/results.md"),
    R("Health insurance", "Humana", "HUM, New York Stock Exchange",
      "Quarterly premiums",
      "Last quarter's premiums by type of plan times growth in Medicare members, with the yearly change in Medicare's payment rate in January.",
      "Medicare Advantage enrolment files (CMS)",
      "Medicare pays per member per month, and the government counts each insurer's members monthly.",
      "Yearly premium guidance, which is the better forecast from January to March.",
      "42 to 62 days",
      "Medicare plans are most of its premiums",
      "Product split from 2017 here", "31 scored (18 outside 2020 to 2023)", "Monthly",
      "Members hardly move after March, so last quarter's premiums do as well.",
      "US government files; no terms against copying were found.",
      (5, 5, 4, 5, 3),
      "https://www.cms.gov/data-research/statistics-trends-and-reports/medicare-advantagepart-d-contract-and-enrollment-data ; see studies/c_humana/results.md"),
    R("Renewable power", "Renova", "9519, Tokyo Stock Exchange",
      "Quarterly group revenue",
      "Two crossed: its own monthly power sold plant by plant, times each plant's legal purchase price.",
      "Renova monthly power sales notices (Japan)",
      "Revenue is power sold times a fixed price, and it lists both for most plants.",
      "Not checked.",
      "15 to 20 days (unverified)",
      "Most of revenue (unverified)",
      "Not checked", "None scored", "Monthly",
      "It also prints planned output, a rival to beat.",
      "The site forbids copying without written permission.",
      (3, 4, 3, 1, 3),
      "https://www.renovainc.com/en/about/ ; see studies/c_renova/results.md"),
]
TEST_RESULT.update({
    "COSCO SHIPPING Holdings": _ct("c_cosco") + "worth building (one independent reviewer). Its subsidiary OOCL's early revenue beat 'same as last quarter' in 21 of 28 quarters outside 2020 to 2023 (75%, miss 3.5% against 10.3%; 2.9% against 9.7% after one correction) and 6 of the last 8. One win to spare. Four counted wins had only 3 to 5 days of lead, all before 2020; without them it would be a caution. A freight price index was tested as a rival for only 8 quarters.",
    "Chow Tai Fook Jewellery": _ct("c_chow_tai_fook") + "build with caution, close to a pass (one independent reviewer, who lowered it from worth building). Its own shop-sales growth won 12 of 16 half-years outside 2020 to 2023 (miss 1.5% against 11.7%) and 5 of the last 8 when the company's own early figures are the rival where it gave them. Both are exactly the minimum, so it is held at caution. Seven of the last eight forecasts were too high.",
    "Humana": _ct("c_humana") + "build with caution (one independent reviewer, who lowered it from worth building). Medicare member counts beat 'year ago times latest growth' in 13 of 18 quarters outside 2020 to 2023 (miss 1.50% against 2.13%) and 6 of the last 8, but one win was by 0.004 of a point. Last quarter's premiums, with company guidance in January to March, do better (0.99%), so the member files add little.",
    "Renova": _ct("c_renova") + "not testable without permission. The site forbids copying its content without written permission, and the signal exists only there. No forecast was made.",
})

# ENAV, China Merchants Port, TravelSky (studies/c_enav, c_cmport, c_travelsky), 25 Dec 2026; one independent reviewer each.
NEW_ROWS += [
    R("Air traffic control", "ENAV", "ENAV, Borsa Italiana (Milan)",
      "Quarterly en-route revenue as billed, before the regulator's balance",
      "Two crossed: Italy's billed traffic units, times Italy's published price per unit, times last quarter's share of that product.",
      "Eurocontrol monthly en-route service units",
      "Airlines are billed on exactly these units at a price fixed for the year, so this is nearly the invoice.",
      "Yearly traffic guidance, and remarks on the latest one or two months of traffic on its calls.",
      "6 to 66 days, median 18 (from a timetable; one quarter has dated proof)",
      "En-route charges are most of its regulated revenue; the balance then changes them",
      "Units from 2018; its reports from 2020 here", "23 scored (11 outside 2020 to 2023)", "Monthly",
      "It is not the revenue investors see: the regulator's balance takes money back or adds it.",
      "The file may be copied with its notice, but not modified without written permission.",
      (3, 4, 2, 5, 4),
      "https://www.eurocontrol.int/publication/en-route-service-units-monitoring ; see studies/c_enav/results.md"),
    R("Ports", "China Merchants Port Holdings", "0144, Hong Kong Exchange",
      "Half-year ports operation revenue",
      "Two crossed: last half's revenue in each region, moved by the change in its own containers and bulk tonnes, times the change in currency.",
      "China Merchants Port monthly volumes by terminal",
      "Port revenue is boxes handled times a tariff, and it prints the boxes for each terminal it consolidates.",
      "Its mainland parent, which includes it, reports quarterly and months earlier.",
      "4 to 45 days",
      "About 94% of group revenue",
      "Files from 2012", "29 half-years scored (21 outside 2020 to 2023, 13 with proven dates)", "Monthly",
      "Since 2020 the parent's quarterly report has been the better guide.",
      "No terms page found, only a copyright line; tables kept local.",
      (3, 5, 4, 4, 3),
      "https://www.cmport.com.hk/EN/investor/Operation.aspx?p=6 ; see studies/c_cmport/results.md"),
    R("Airline booking systems", "TravelSky Technology", "0696, Hong Kong Exchange",
      "Half-year aviation information technology revenue",
      "Same half last year, moved by the growth in its own count of bookings.",
      "TravelSky monthly operation data",
      "It earns a fee for each booking it processes, and it prints the count each month.",
      "None with a number.",
      "14 to 66 days, median 36.5",
      "57% of revenue",
      "Counts from 2008 here", "30 half-years scored (22 outside 2020 to 2023)", "Monthly",
      "The monthly papers could not be opened, and fees per booking drift down.",
      "The host of the monthly papers refuses scripts; permission is needed.",
      (4, 4, 4, 1, 4),
      "https://www1.hkexnews.hk/ ; see studies/c_travelsky/results.md"),
]
TEST_RESULT.update({
    "ENAV": _ct("c_enav") + "too few quarters (one independent reviewer). Italy's billed traffic units times the published price missed by only 0.39% and beat the hardest simple forecast (2.25%) in 10 of the 11 quarters that count, but 12 are needed. Against ENAV's own guidance and traffic remarks it won 7 of 11, or 6 to 9 depending on how some remarks are read. Only one quarter has dated proof that the last month was out in time.",
    "China Merchants Port Holdings": _ct("c_cmport") + "build with caution (one independent reviewer). Its own terminal volumes beat 'last half times the change in the headline container total' in 10 of 13 half-years with proven dates outside 2020 to 2023 (miss 3.1% against 7.3%), and in 15 of 21 with the unproven ones; one win fewer fails the bar. Since 2024 it won 3 of 5 with no smaller miss (3.4% against 3.2%), and since 2020 the parent's quarterly report has been the better guide.",
    "TravelSky Technology": _ct("c_travelsky") + "build with caution, but it cannot be used yet (one independent reviewer). Growth in its own booking count beat 'same as the last half' in 19 of 22 half-years outside 2020 to 2023 (miss 2.3% against 5.5%), but 'a year ago times latest growth' in only 13. The monthly papers sit on a site that refuses scripts, so the counts were taken from the later results papers. Since July 2024 'same half last year' was closer in all three counted half-years.",
})

# Weichai, Porsche SE, Yamato, Getlink, MTR, Legend Holdings, Meridian, Avanza, Matsuda, PrairieSky, 25 and 26 Dec 2026;
# one independent reviewer for each test that was scored. ENAV moves from too few quarters to caution.
NEW_ROWS += [
    R("Machinery", "Weichai Power", "2338, Hong Kong Exchange",
      "Half-year revenue of the forklift and warehouse segment",
      "Two crossed: KION's revenue in euros, times the yuan rate, times the last ratio between the two reports.",
      "KION Group results; ECB Data Portal",
      "The segment is KION's income statement turned into yuan, and KION reports about four weeks earlier.",
      "KION itself reports first; that is the signal.",
      "13 to 35 days, median 28",
      "36% to 50% of group revenue",
      "2015 on", "23 half-years scored (15 outside 2020 to 2023)", "Half-yearly",
      "Largely bookkeeping, and no win to spare.",
      "Hong Kong exchange filings used under an owner-reported permission.",
      (4, 3, 3, 4, 5),
      "https://www.hkexnews.hk/ ; see studies/c_weichai/results.md"),
    R("Holding companies", "Porsche SE", "PAH3, Frankfurt (Xetra)",
      "Quarterly profit share from Volkswagen",
      "Volkswagen's own profit for the quarter, moved on by the last known gap between the two reports.",
      "Volkswagen quarterly results",
      "Porsche SE books its share of Volkswagen's profit, and Volkswagen reports about two weeks earlier.",
      "Volkswagen itself reports first; that is the signal.",
      "Median 14 days",
      "Most of its profit",
      "2019 on here", "31 quarters scored (15 outside 2020 to 2023)", "Quarterly",
      "Share owned times profit, with goodwill added back, is a simpler and closer sum.",
      "Volkswagen's site bars commercial use; no figures were taken there.",
      (3, 5, 3, 4, 4),
      "https://www.porsche-se.com/ ; see studies/c_porsche_se/results.md"),
    R("Parcels", "Yamato Holdings", "9064, Tokyo Stock Exchange",
      "Quarterly parcel revenue (volume times unit price)",
      "Its own monthly parcel counts, times last year's price per parcel, times the latest price growth.",
      "Yamato monthly parcel notices",
      "Parcel revenue is parcels times price, and it prints the parcels each month.",
      "Yearly forecasts of volume and price.",
      "20 to 34 days, median 25",
      "Its main business",
      "2013 on", "49 quarters scored (33 outside 2020 to 2023)", "Monthly",
      "Year ago times latest growth does as well and is known about 90 days ahead.",
      "Personal use only; tables kept local.",
      (4, 5, 5, 4, 4),
      "https://www.yamato-hd.co.jp/ ; see studies/c_yamato/results.md"),
    R("Rail tunnel", "Getlink", "GET, Euronext Paris",
      "Quarterly Channel Tunnel Shuttle revenue",
      "Two crossed: its own monthly truck and car counts, times the latest growth in revenue per vehicle, with half of revenue moving with the pound.",
      "Eurotunnel traffic figures; ECB Data Portal",
      "Shuttle revenue is vehicles carried times the fare.",
      "None for this line.",
      "3 to 19 days, median 14",
      "Its largest revenue line in Q3 2026 (EUR 254m)",
      "Monthly notices from August 2016", "35 quarters scored (23 outside 2020 to 2023)", "Monthly",
      "Most of the edge over the hardest rival is price growth, not the counts.",
      "Notices read in the French state's open store, open licence 2.0 with credit.",
      (3, 4, 4, 4, 4),
      "https://echanges.dila.gouv.fr/OPENDATA/AMF/BWR/ ; see studies/c_getlink/results.md"),
    R("Railways", "MTR Corporation", "0066, Hong Kong Exchange",
      "Half-year revenue of Hong Kong Transport Operations",
      "Its own monthly passengers on five services, times last half's revenue per passenger, times the announced fare change.",
      "MTR monthly passenger numbers (Hong Kong)",
      "Fare revenue is passengers times the fare, and both are public.",
      "None with a number.",
      "8 to 26 days, median 14.5 (dated proof for 12 of 20 half-years)",
      "About 45% of group revenue",
      "2010 on", "28 half-years scored (20 outside 2020 to 2023)", "Monthly",
      "Total passengers alone do nearly as well, and better since 2024.",
      "Personal, non-commercial use only; the table is kept local.",
      (3, 4, 4, 4, 4),
      "https://www.mtr.com.hk/en/corporate/investor/patronage.php ; see studies/c_mtr/results.md"),
    R("Holding companies", "Legend Holdings", "3396, Hong Kong Exchange",
      "Half-year group revenue",
      "Two crossed: Lenovo's revenue in dollars, times the yuan rate, plus the rest of the group a year ago.",
      "HKEXnews (Hong Kong); ECB Data Portal",
      "Lenovo is about 92% of its revenue and reports first.",
      "Lenovo itself reports first; that is the signal.",
      "10 to 55 days, median 14",
      "All of its revenue",
      "2015 on", "21 half-years scored (13 outside 2020 to 2023)", "Quarterly",
      "Lenovo's revenue times the last ratio, a one-line sum, does as well.",
      "Hong Kong exchange filings used under an owner-reported permission.",
      (4, 5, 3, 4, 5),
      "https://www.hkexnews.hk/ ; see studies/c_legend/results.md"),
    R("Electricity", "Meridian Energy", "MEL, New Zealand Exchange",
      "Half-year energy margin in New Zealand",
      "The sum of its own monthly table of volumes, prices and costs, plus the gap to the reported margin in the last results.",
      "Meridian Energy monthly operating reports",
      "The monthly table holds nearly every part of the margin.",
      "None with a margin, except the regulator's weekly figures for July to December 2024 (left out).",
      "29 to 46 days, median 40",
      "Its whole trading margin before operating costs",
      "2014 on", "23 half-years scored (14 outside 2020 to 2023)", "Monthly",
      "Almost all bookkeeping: the plain sum of the table does about as well as the formula.",
      "Personal and research use only; tables kept local.",
      (5, 5, 3, 4, 3),
      "https://www.meridianenergy.co.nz/ ; see studies/c_meridian/results.md"),
    R("Online brokers", "Avanza Bank", "AZA, Nasdaq Stockholm",
      "Quarterly operating income",
      "Its own monthly trades and balances, times last quarter's income per unit.",
      "Avanza monthly statistics",
      "Income follows trades, loans and deposits, and it prints them each month.",
      "The monthly statistics themselves.",
      "About 10 to 13 days (not measured)",
      "All of its income",
      "2015 on", "None scored", "Monthly",
      "The site bans scripts of every kind.",
      "Terms forbid robots and other automatic tools; permission is needed.",
      (3, 5, 4, 1, 3),
      "https://investors.avanza.se/ ; see studies/c_avanza/results.md"),
    R("Metal recycling", "Matsuda Sangyo", "7456, Tokyo Stock Exchange",
      "Quarterly precious metals revenue",
      "Two crossed: monthly gold, silver, platinum and palladium prices, times the yen rate.",
      "ECB Data Portal",
      "It sells recovered metals near the market price.",
      "Yearly guidance.",
      "About five weeks (not measured)",
      "About 85% of revenue",
      "2015 on if the site may be used", "None scored", "Monthly",
      "Gold in yen alone may do all the work.",
      "The site's Japanese terms ask for permission before copying; its English page allows private use.",
      (5, 5, 3, 2, 4),
      "https://www.matsuda-sangyo.co.jp/ ; see studies/c_matsuda/results.md"),
    R("Oil and gas royalties", "PrairieSky Royalty", "PSK, Toronto Stock Exchange",
      "Quarterly royalty production revenue",
      "Two crossed: Alberta's official oil and gas prices, times last quarter's royalty volumes.",
      "Alberta oil par prices",
      "A royalty is a share of output at the local price.",
      "None known.",
      "About 10 to 26 days (not measured)",
      "93% of revenue",
      "2015 on if the site may be used", "None scored", "Monthly",
      "The US oil price in Canadian dollars holds most of the signal.",
      "The company's notice warns against copying; permission is needed for 2015 to 2019.",
      (3, 5, 3, 2, 3),
      "https://www.prairiesky.com/ ; see studies/c_prairiesky/results.md"),
]
TEST_RESULT.update({
    "ENAV": _ct("c_enav") + "build with caution (two independent reviews). With its 2016 to 2019 reports added, Italy's billed traffic units times the published price beat the hardest simple forecast in 20 of 23 quarters outside 2020 to 2023 (miss 0.57% against 2.40%) and 7 of the last 8. Against ENAV's own guidance and traffic remarks it won 19 of 23 but only 4 of the last 8, where 5 are needed. It forecasts the billed amount, before the regulator's balance.",
    "Weichai Power": _ct("c_weichai") + "build with caution (one independent reviewer). KION's earlier report in yuan beat the hardest simple forecast of the forklift segment in 11 of 15 half-years outside 2020 to 2023 (miss 1.1% against 1.9%) and 5 of the last 8, both with no win to spare. Largely bookkeeping: euros times the exchange rate alone misses by 1.0%.",
    "Porsche SE": _ct("c_porsche_se") + "skip (one independent reviewer). Volkswagen's earlier profit beat 'same as last quarter' in 13 of 15 quarters outside 2020 to 2023 (miss 10.5% against 33.3%), but the plain sum of share owned times profit, with goodwill added back, was closer (7.0%) and we won only 8 of 15 against it.",
    "Yamato Holdings": _ct("c_yamato") + "skip (one independent reviewer). Its own monthly parcel counts beat 'year ago times latest growth' in 19 of 33 quarters outside 2020 to 2023 with a slightly larger miss (1.71% against 1.67%), and 4 of the last 8. The simple forecast needs no counts and is known about 90 days ahead.",
    "Getlink": _ct("c_getlink") + "build with caution (one independent reviewer, who lowered it from worth building). Its own truck and car counts beat 'year ago, adjusted for the pound, times growth in vehicles' in 17 of 23 quarters outside 2020 to 2023 (miss 1.6% against 2.9%) and 6 of the last 8, but one flipped quarter fails the bar, and nearly all the edge over that rival is price growth.",
    "MTR Corporation": _ct("c_mtr") + "build with caution, only just (one independent reviewer, who raised it from failed). Its monthly passengers by service beat 'last half times total passengers' in 12 of 20 half-years outside 2020 to 2023 (miss 1.5% against 1.9%) and 6 of the last 8. Without January to June 2019 the lead falls under the bar, and since 2024 a simpler sum has been closer.",
    "Legend Holdings": _ct("c_legend") + "skip (one independent reviewer). Lenovo's earlier report pins its revenue to within 1.6%, but the formula beat the plain sum with the same report in only 5 of 13 half-years outside 2020 to 2023 (miss 1.57% against 1.50%).",
    "Meridian Energy": _ct("c_meridian") + "worth building against the simple forecasts (one independent reviewer). Adding up its own monthly table beat 'same as last half' in 12 of 14 half-years outside 2020 to 2023 (miss 0.8% against 7.0%) and 7 of the last 8, about 40 days early; 11 of 14 with its own 2013 forecast put in. Almost all bookkeeping: against the plain sum of the same table the formula won only 7 of 14, so the value is in the table, not in our last step.",
    "Avanza Bank": _ct("c_avanza") + "not testable without permission. The site's terms forbid every kind of automatic tool. No forecast was made.",
    "Matsuda Sangyo": _ct("c_matsuda") + "not testable for now. The site's Japanese terms ask for permission before copying, and other sources hold 11 quarters outside 2020 to 2023 where 12 are needed. No forecast was made.",
    "PrairieSky Royalty": _ct("c_prairiesky") + "not testable for now. The company's notice warns against copying, and other sources hold 11 quarters outside 2020 to 2023 where 12 are needed. No forecast was made.",
})

# Overnight tests of 26 Dec 2026: Evergreen Marine, Vestas, Luk Fook, Chow Sang Sang, Insteel, Constellium, NVR;
# then six European groups, CCU, Osaka Gas, Lenovo, Expeditors and a pool of ten; every scored one reviewed by one independent reviewer
NEW_ROWS += [
    R("Container shipping", "Evergreen Marine", "2603, Taiwan Stock Exchange",
      "Quarterly gross margin",
      "Three crossed: known revenue, over last quarter's costs moved by the oil price and the dollar.",
      "World Bank Pink Sheet; ECB Data Portal",
      "Ship lines' costs move slowly, so early revenue shows most of the margin.",
      "Monthly revenue by the 10th of the next month; no early margin.",
      "30 to 34 days",
      "Whole company",
      "2014 on", "41 quarters scored (33 outside 2020 to 2023)", "Monthly",
      "A plainer rule, costs moving partly with revenue, was closer.",
      "The Taiwan exchange's website bars automated downloads; reported quarterly revenue stood in for the monthly notices.",
      (5, 5, 5, 2, 4),
      "https://www.worldbank.org/en/research/commodity-markets ; see studies/c_evergreen_marine/results.md"),
    R("Wind turbines", "Vestas Wind Systems", "VWS, Nasdaq Copenhagen",
      "Quarterly gross margin",
      "Three crossed: the average price of the orders now being built, less the change in steel cost, with the share of sales from turbines.",
      "Eurostat database",
      "Turbines are built one to two years after the order, so old prices set today's margin.",
      "Yearly profit guidance.",
      "28 to 50 days, median 37",
      "Whole company",
      "2014 on", "51 quarters scored (35 outside 2020 to 2023)", "Quarterly",
      "Order prices move more with the kind of order than with profit.",
      "None for the signal: Eurostat allows free re-use.",
      (4, 5, 5, 5, 3),
      "https://ec.europa.eu/eurostat ; see studies/c_vestas/results.md"),
    R("Gold jewellery", "Luk Fook Holdings", "0590, Hong Kong Stock Exchange",
      "Half-year gross margin",
      "Three crossed: the gold price now against the price when the stock was bought, dated by the company's stock days, and its product mix.",
      "World Bank Pink Sheet; HKEXnews (Hong Kong)",
      "Old gold is sold at today's price, so a rise in gold widens the margin.",
      "Quarterly sales updates, without a margin.",
      "35 days or more, median 57.5",
      "Whole company",
      "2011 on", "32 half-years scored (24 outside 2020 to 2023)", "Monthly",
      "A gold rule that picks its own delay does nearly as well.",
      "HKEX permission is reported by the owner; we have not seen it.",
      (5, 5, 4, 4, 4),
      "https://www.worldbank.org/en/research/commodity-markets ; see studies/c_luk_fook/results.md"),
    R("Gold jewellery", "Chow Sang Sang", "0116, Hong Kong Stock Exchange",
      "Half-year gross margin",
      "The rule built for Luk Fook, unchanged: gold now against gold when the stock was bought, with its hedges taken off.",
      "World Bank Pink Sheet; HKEXnews (Hong Kong)",
      "Old gold is sold at today's price, so a rise in gold widens the margin.",
      "None found with a margin.",
      "Not stated here; see the write-up",
      "Whole company",
      "2011 on", "32 half-years scored (24 outside 2020 to 2023)", "Monthly",
      "It books gold hedges in its cost of sales, which hides the gain.",
      "HKEX permission is reported by the owner; we have not seen it.",
      (4, 5, 4, 4, 4),
      "https://www.worldbank.org/en/research/commodity-markets ; see studies/c_luk_fook/results.md"),
    R("Steel wire products", "Insteel Industries", "IIIN, NYSE",
      "Quarterly gross margin",
      "Three crossed: the import price of steel wire rod a few months back against now, US tariffs, and the rod share of cost.",
      "US steel import files (Census); Federal Register",
      "It charges its oldest stock first, so earlier rod prices set this quarter's cost.",
      "Only remarks on calls.",
      "15 days or more, median 18",
      "Whole company",
      "2015 on", "44 quarters scored (28 outside 2020 to 2023)", "Monthly",
      "It buys mostly US rod, whose price can part from the import price.",
      "None: US government data.",
      (3, 5, 5, 5, 4),
      "https://www.census.gov/foreign-trade/Press-release/steel_hist.html ; see studies/c_insteel/results.md"),
    R("Aluminium products", "Constellium", "CSTM, NYSE",
      "Quarterly metal price lag (the gain or loss from selling metal bought at an older price)",
      "Four crossed: aluminium price now against when the stock was bought, tonnes sold, exchange rate and the US import duty.",
      "World Bank Pink Sheet; ECB Data Portal; Federal Register",
      "It holds metal for about two months and sells at the newer price.",
      "None: its guidance leaves this line out.",
      "16 days or more, median 20",
      "One line of profit, large only when prices jump",
      "2016 on", "40 quarters scored (24 outside 2020 to 2023)", "Monthly",
      "All of the gain comes from 2025 and 2026.",
      "The company's site allows private use only.",
      (3, 3, 5, 5, 4),
      "https://www.worldbank.org/en/research/commodity-markets ; see studies/c_constellium/results.md"),
    R("Homebuilding", "NVR", "NVR, NYSE",
      "Quarterly homebuilding revenue",
      "Three crossed: its own order backlog, a rival's earlier results, and US housing construction data.",
      "SEC EDGAR APIs; US housing starts and completions",
      "It builds only after a customer signs, so the backlog is next quarter's revenue.",
      "None; it gives no forecast.",
      "Median 28 days by the rival's results date; 12 on average by the filing used",
      "Nearly all revenue",
      "2015 on", "35 quarters scored (19 outside 2020 to 2023)", "Quarterly",
      "The share of the backlog handed over moves between 46% and 62%.",
      "NVR's own site refuses scripts.",
      (3, 5, 4, 4, 4),
      "https://www.census.gov/construction/nrc/ ; see studies/c_nvr/results.md"),
    R("Mixed European groups", "Six European groups (Addtech, Indutrade, Lagercrantz, Loomis, Randstad, Securitas)", "Stockholm and Amsterdam exchanges",
      "Quarterly total revenue",
      "Four crossed: last organic growth, currency moves, working days, and companies bought.",
      "ECB Data Portal",
      "Revenue a year ago, moved by the parts that can be worked out before the report.",
      "None found that gives the figure.",
      "12 days or more, median 27",
      "Whole company",
      "2016 on", "161 company-quarters scored, in 27 calendar quarters, all outside 2020 to 2023", "Daily",
      "Almost all of it is known arithmetic; purchases by name add almost nothing.",
      "None for the signal: ECB rates are free with credit.",
      (4, 5, 5, 5, 2),
      "https://data.ecb.europa.eu/ ; see studies/c_revenue_bridge/results.md"),
    R("Beer and soft drinks", "CCU (Compania Cervecerias Unidas)", "CCU, NYSE and Santiago",
      "Quarterly sales of its International Business segment (mostly Argentina), in Chilean pesos",
      "Three crossed: Argentine inflation, the closing exchange rate, and the rewriting of earlier months at the new rate.",
      "Argentina official time series API; Argentina central bank data API (BCRA)",
      "Accounting rules restate the year so far each quarter, so a peso fall also shrinks months already reported.",
      "None found.",
      "21 to 43 days, median 23",
      "One segment",
      "2018 on", "33 quarters scored (16 outside 2020 to 2023)", "Monthly",
      "The quarter's own sales are hard to forecast, and purchases in 2018 and 2024 blur them.",
      "The price feed's own metadata gives CC BY 4.0; the portal's licence page could not be opened.",
      (4, 3, 4, 4, 2),
      "https://datos.gob.ar/ ; see studies/c_argentina_reset/results.md"),
    R("Generic medicines", "Japanese drug makers (Sawai, Towa and others)", "Tokyo Stock Exchange",
      "Change in gross margin after each state price cut, against the group average",
      "Two crossed: the health ministry's old and new price lists, weighted by how much of each drug is used.",
      "Japan drug price lists and use counts (health ministry)",
      "The state sets every prescription price, so a cut goes straight to the maker's margin.",
      "Some makers give their own average cut to the trade press (not checked).",
      "Not measured",
      "Whole company",
      "Lists from 2013; makers' reports mostly from 2023", "3 price cuts outside 2020 to 2023; none scored", "Yearly",
      "All makers share the same cut, so more makers add no separate events.",
      "None for the lists (Public Data License 1.0, with credit); two makers' sites forbid copying.",
      (4, 5, 1, 3, 1),
      "https://www.mhlw.go.jp/ ; see studies/c_drug_price_list/results.md"),
    R("City gas", "Osaka Gas (Daigas Group)", "9532, Tokyo Stock Exchange",
      "Quarterly time lag profit in gas (the gain or loss from selling prices following fuel costs late)",
      "Three crossed: Japan's import prices of liquefied gas, the billing rule's delay, and gas volumes.",
      "Japan trade statistics",
      "Household gas prices follow import costs a few months late, so a price move leaves a gain or a loss for a while.",
      "Its own yearly forecast of the lag, updated during the year.",
      "0 to 20 days, usually 6",
      "One part of profit",
      "2011 on", "62 quarters scored (46 outside 2020 to 2023)", "Monthly",
      "A plain price change with a learned delay does nearly as well.",
      "The company's terms allow personal use only; its figures are kept local.",
      (2, 3, 5, 5, 3),
      "https://www.customs.go.jp/toukei/suii/html/time.htm ; see studies/c_japan_city_gas/results.md"),
    R("Tissue and nappies", "Kimberly-Clark de Mexico", "KIMBER, Mexican Stock Exchange",
      "Quarterly gross margin",
      "The peso-dollar rate one to two quarters earlier, with pulp prices if a free source allows it.",
      "ECB Data Portal",
      "Pulp and energy cost dollars while sales are in pesos.",
      "Not checked.",
      "Not measured",
      "Whole company",
      "2021 on", "11 quarters outside 2020 to 2023 readable; none scored", "Daily",
      "Recent margins were seen in a search summary, so only older quarters would be a clean test.",
      "The company's site refuses scripts; the Mexican exchange bans copying without written consent.",
      (4, 5, 2, 2, 3),
      "https://web.quartr.com/m/companies/11309 ; see studies/c_kimberly_clark_mexico/results.md"),
    R("Computers and phones", "Lenovo", "0992, Hong Kong Stock Exchange",
      "Quarterly gross margin",
      "The price of memory chips one to two quarters earlier.",
      "Bank of Japan statistics",
      "Makers of PCs and phones buy memory, so dearer chips should squeeze the margin later.",
      "Only occasional remarks.",
      "75 days or more, median 90",
      "Whole company",
      "2009 on", "70 quarters scored (54 outside 2020 to 2023)", "Monthly",
      "Only five separate jumps in memory prices.",
      "The Bank allows copying with credit but not commercial use; its table is kept local.",
      (5, 5, 5, 4, 4),
      "https://www.boj.or.jp/en/about/copyright.htm ; see studies/c_memory_buyers/results.md"),
    R("Freight forwarding", "Expeditors", "EXPD, NYSE",
      "Quarterly ocean net revenue (ocean revenue less the ship space it bought)",
      "Two crossed: OOCL's and Kuehne+Nagel's earlier reports, giving freight rates and forwarders' profit per box.",
      "OOIL quarterly operating updates (HKEXnews)",
      "It buys ship space and resells it, so rates and rivals' margins should show its own.",
      "None found with an ocean figure.",
      "4 to 46 days, median 12",
      "One of three business lines",
      "2013 on", "47 quarters scored (31 outside 2020 to 2023)", "Quarterly",
      "Kuehne+Nagel always reports the fourth quarter after Expeditors.",
      "HKEX permission is reported by the owner; we have not seen it. Expeditors' own site bars AI scripts.",
      (3, 3, 5, 3, 3),
      "https://www.hkexnews.hk/ ; see studies/c_expeditors/results.md"),
    R("Sellers of priced goods", "Stock clock pool (ten firms: steel, copper, coffee, gold, cotton, lead)", "New York, Toronto and Hong Kong exchanges",
      "Gross margin of the next quarter or half-year",
      "Two crossed: the price of the firm's main good now against when its stock was filled, dated by its own stock days.",
      "World Bank Pink Sheet; Statistics Canada data; SEC EDGAR APIs; HKEXnews (Hong Kong)",
      "Goods bought at an old price are sold at today's, so a price rise should widen the margin for a while.",
      "Hong Kong firms often print profit alerts, usually with no margin.",
      "18 days or more, median 35",
      "Whole company",
      "2010s on", "228 firm-periods scored outside 2020 to 2023", "Monthly",
      "It assumes the firm passes a price change on in full; most do not.",
      "HKEX permission is reported by the owner; we have not seen it.",
      (4, 5, 5, 4, 3),
      "https://www.worldbank.org/en/research/commodity-markets ; see studies/c_stock_clock/results.md"),
]
TEST_RESULT.update({
    "Evergreen Marine": _ct("c_evergreen_marine") + "skip (one independent reviewer). Known revenue over last quarter's costs, moved by oil and the dollar, beat 'costs move partly with revenue' in 17 of 33 quarters outside 2020 to 2023 and missed by more (3.85 against 3.26 points of margin). Yang Ming and Wan Hai, tested beside it, had too few quarters to judge.",
    "Vestas Wind Systems": _ct("c_vestas") + "skip (one independent reviewer). Prices of the orders being built, less steel, beat the margin implied by its own yearly guidance in only 11 of 35 quarters outside 2020 to 2023 (miss 2.93 against 2.23 points). The average of the last four quarters, tried afterwards, was closer still (1.92).",
    "Luk Fook Holdings": _ct("c_luk_fook") + "build with caution (one independent reviewer, who lowered it from worth building). Gold now against gold when the stock was bought beat the hardest simple forecast named beforehand in 18 of 24 half-years outside 2020 to 2023 (miss 1.21 against 1.52 points) and 6 of the last 8. A gold rule that learns its own delay misses by 1.41 and we win only 13 of 24 against it, and the company's stock days are not shown to add anything over a flat 180 days.",
    "Chow Sang Sang": _ct("c_luk_fook") + "skip (one independent reviewer). The rule built for Luk Fook, unchanged, won 3 of 24 half-years outside 2020 to 2023 (miss 3.47 against 1.87 points). It books its gold hedges in cost of sales.",
    "Insteel Industries": _ct("c_insteel") + "skip (one independent reviewer). Steel rod prices from a few months back beat 'same as last quarter' in 14 of 28 quarters outside 2020 to 2023 (miss 2.82 against 3.02 points), 7% better where caution needs 10%. A longer delay looked better, but only after the score, so it does not count.",
    "Constellium": _ct("c_constellium") + "build with caution (one independent reviewer). Aluminium prices, tonnes, the exchange rate and the US duty beat the hardest simple forecast in 15 of 24 quarters outside 2020 to 2023 (miss 8.4m against 16.8m, euros then dollars) and 7 of the last 8. It rests entirely on 2025 and 2026: without them it is a skip. A harder rule found on review misses by 13.1m.",
    "NVR": _ct("c_nvr") + "skip (one independent reviewer). Its backlog with a rival's results and US housing construction data beat 'year ago times latest growth' in 9 of 19 quarters outside 2020 to 2023 (miss 7.33% against 7.09%). The outside data added nothing to the backlog alone. The backlog tells the price per home, not how many are handed over.",
    "Six European groups (Addtech, Indutrade, Lagercrantz, Loomis, Randstad, Securitas)": _ct("c_revenue_bridge") + "build with caution, at its lowest edge (one independent reviewer). The known parts of revenue beat 'year ago times last growth and purchases, with currency' in 91 of 161 company-quarters outside 2020 to 2023 (miss 2.63% against 2.96%), but not in the last 8 quarters. Leaving out any one of 15 of the 27 quarters gives a skip, and so does giving the simple forecast the same working-day step (2.70%).",
    "CCU (Compania Cervecerias Unidas)": _ct("c_argentina_reset") + "skip (one independent reviewer). The formula fixed beforehand beat 'same quarter a year ago' in 6 of 16 quarters outside 2020 to 2023 and missed by more (29.6% against 22.2%). With one accounting assumption corrected before scoring it won 9 of 16 (16.3% against 18.9%), but that correction came after the results had been opened, and leaving out any one of four quarters undoes it. It needs new quarters.",
    "Japanese drug makers (Sawai, Towa and others)": _ct("c_drug_price_list") + "too few quarters to judge. All makers face the same state price cut on the same day, and only 3 cuts outside 2020 to 2023 can be tested where 12 are needed; opening every older report would give 8 at most. No forecast was made.",
    "Osaka Gas (Daigas Group)": _ct("c_japan_city_gas") + "skip, narrowly (one independent reviewer). Japan's gas import prices, run through the billing rule, beat a plain price change with a learned delay in 26 of 46 quarters outside 2020 to 2023 (miss 3.3 against 3.5 billion yen), 7% better where caution needs 10%. The import prices themselves gave the right direction in 44 of 46 quarters, but the plain rule uses them too.",
    "Kimberly-Clark de Mexico": _ct("c_kimberly_clark_mexico") + "too few quarters to judge. Only 11 quarters outside 2020 to 2023 can be read where 12 are needed; older reports need the company's permission. No forecast was made.",
    "Lenovo": _ct("c_memory_buyers") + "skip (one independent reviewer). Memory prices one to two quarters back beat 'same as last quarter' in only 6 of 54 quarters outside 2020 to 2023 (miss 0.77 against 0.77 points); in 44 of them the fitted link was zero. HP and Xiaomi, tested beside it, also skip.",
    "Expeditors": _ct("c_expeditors") + "skip (one independent reviewer, who corrected a small slip in the scorer). OOCL's and Kuehne+Nagel's earlier reports beat a plain rule using OOCL's prices and boxes in 13 of 31 quarters outside 2020 to 2023 (miss 7.08% against 5.90%), and 'same as last quarter' (6.61%) in only 14.",
    "Stock clock pool (ten firms: steel, copper, coffee, gold, cotton, lead)": _ct("c_stock_clock") + "skip (one independent reviewer). Each firm's main price, dated by its own stock days, beat the hardest simple forecast in only 86 of 228 firm-periods outside 2020 to 2023 (miss 2.41 against 1.78 points of margin), and lost at all ten firms and in all six price stories. A flat 60-day age did better than own stock days, and still lost.",
})
