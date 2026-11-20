# Study 1: Do pest and disease detections move commodity prices?

## 1. Verdict

**Weak.** Large bird flu losses in US laying flocks were followed by bigger egg price moves than usual, but the *first* detection of a wave predicts nothing reliable, and the price rise only passes the statistical bar when 2022 to 2023 are included. First findings of African swine fever showed no reliable effect on the world pork price.

## 2. What was tested

- **Main (one-day test):** after bird flu was confirmed in US commercial egg-laying flocks, did the US retail egg price rise more than usual over the next 1, 3 and 6 months? US, Feb 2022 to Oct 2026, against every other month since Jan 2000.
- **Extra:** after a country's first finding of African swine fever (a deadly pig virus), did the world pork price move more than usual? 20 first findings, Aug 2018 to Oct 2024.

## 3. Data used

| Source | Series and dates | In the CSV? |
|---|---|---|
| [FRED](https://fred.stlouisfed.org/graph/fredgraph.csv?id=APU0000708111) (from BLS) | APU0000708111, US retail price, grade A large eggs, $/dozen, monthly, Jan 1980 to Oct 2026 (Oct 2025 missing: US government shutdown) | Yes |
| [USDA APHIS](https://www.aphis.usda.gov/livestock-poultry-disease/avian/avian-influenza/hpai-detections/commercial-backyard-flocks) | Confirmed bird flu detections by date, state, flock type, birds affected: 2,316 flocks, 140 commercial egg-layer flocks (156.6 million hens), 8 Feb 2022 to 18 Nov 2026 | **No, outside source** |
| [FRED](https://fred.stlouisfed.org/graph/fredgraph.csv?id=PPORKUSDM) (from IMF) | PPORKUSDM, global price of swine (US lean hogs), monthly, Jan 1992 to Sep 2026 | Yes |
| [USDA PSD Online](https://apps.fas.usda.gov/psdonline/downloads/psd_livestock_csv.zip) | Pork production, exports, imports by country, yearly | Yes |
| [FAO ASF update, Asia-Pacific](https://www.fao.org/animal-health/situation-updates/asf-in-asia-pacific/en) and [Friedrich-Loeffler-Institut](https://www.fli.de/en/news/short-messages/short-message/first-case-of-african-swine-fever-in-wild-boar-in-germany/) | First-outbreak month for 19 Asian countries and Germany (10 Sep 2020); typed into `asf_events.csv` | **No, outside sources** |
| [CRS report R44114](https://www.everycrsreport.com/files/20150720_R44114_a4fd09a8761af2e35ed81d942bb7381418e918d4.html) | 2014-15 outbreak: 38.4 million hens lost, last case 17 Jun 2015 (cross-check only) | **No, outside source** |

## 4. Method

1. Added up hens lost each month from the APHIS list.
2. Defined three sets of event months: **wave starts** (first layer detection after 3+ quiet months, the closest match to "first detection"), **large-loss months** (5 million+ hens lost), and **any detection**.
3. Measured the egg price change from the month before each event to 1, 3 and 6 months later.
4. Compared with all other windows of the same length since 2000. The **p-value** (chance of a gap this big from luck alone; under 0.05 is the usual bar) comes from sliding the whole event calendar through history, which respects the way outbreaks bunch together.
5. Also checked moves in either direction and the **correlation** (how closely two series move together, from -1 to 1) of hens lost with price change.
6. Repeated without 2020 to 2023, then ran the same test for swine fever.

## 5. Results

**Bird flu and US egg prices: 3-month change after the event month**

| Event set | Events | Avg change after | Avg change, other months | p-value | Avg size of move either way, events vs other |
|---|---|---|---|---|---|
| Wave starts, all years | 4 | +7.7% | +0.9% | 0.14 | 18.7% vs 10.7% |
| Wave starts, without 2020-23 | 2 | -8.0% | +0.5% | 0.83 | 14.3% vs 9.7% |
| 5M+ hens lost, all years | 11 | +15.4% | +0.5% | 0.01 | 25.0% vs 10.3% (p 0.02) |
| 5M+ hens lost, without 2020-23 | 7 | +6.0% | +0.3% | 0.21 | 22.6% vs 9.4% (p 0.04) |
| Any detection, all years | 30 | +8.7% | +0.2% | 0.01 | 23.3% vs 9.5% |
| Any detection, without 2020-23 | 19 | -1.0% | +0.6% | 0.69 | 22.5% vs 8.8% (p 0.02) |

- Correlation of hens lost with the next 3-month price change: 0.43 for 2022-26 (p < 0.01); 0.38 for 2024-26 alone (p 0.04), but only 0.08 on ranks, so a few huge months (Dec 2024 to Feb 2025, 11.3 to 18.8 million hens each) carry it. Each million hens lost went with about +2.4% on the 3-month change.
- 2015 cross-check: eggs went from $1.96 (May) to $2.94 (Aug). The 3-month change from June 2015 (+50%) is in the top 1% of windows since 2000.
- Late in a wave prices often fall while losses continue (May 2025: 5.2 million hens lost, price down from the March peak of $6.23).

**Swine fever first findings and world pork price: 3-month change**

| Event set | Events | Avg change after | Avg change, other months | p-value |
|---|---|---|---|---|
| All first findings | 19 | +5.8% | +0.2% | 0.09 |
| Without 2020-23 | 10 | -3.2% | +0.5% | 0.71 |
| China, Aug 2018 (49% of world pork output) | 1 | -14.1% | | |
| Germany, Sep 2020 (EU: 41% of world pork exports) | 1 | +30.0% | | |

The two big-country events point opposite ways; other news (2018 US-China tariffs, the 2020 COVID rebound) dominates the US hog price.

## 6. What this means for the company ideas

- **Cal-Maine Foods: build with caution.** Hens lost (not first detections) does move egg prices, but mainly early in big waves, and the model should use wholesale rather than retail prices.
- **Dole: skip for now.** Nothing here tests banana or fruit diseases.
- **Deoleo: skip for now.** Olive disease data is too thin (below); olive oil was not tested.
- **FMC: skip for now.** Only prices were tested, not demand for crop chemicals, and no general pest-to-price effect showed outside eggs.
- **UPL: skip for now.** Same reason as FMC.

## 7. Limits and next steps

- **WOAH WAHIS** is readable only through its web app, so the USDA APHIS list replaced it. That list sits in a Tableau dashboard and was downloaded by hand; `get_data.py` says how to refresh it. It starts in Feb 2022.
- Only 4 wave starts, 2 outside 2020-23: too few to settle the "first detection" question.
- The Pink Sheet file (January 2026 edition) has no egg or pork series, so it was not used. The EU Agri-food Data Portal pig price API returned a server error.
- **Locusts and olive disease were not attempted:** Locust Watch gives narrative bulletins, not a dated table, and locusts rarely reach big wheat exporters; olive disease has few, slow-spreading detections, and drought drives olive oil prices.
- Next: weekly wholesale egg prices (USDA AMS), dated 2014-15 detections, and EU pig prices for Germany's and Spain's swine fever events. No free key is needed for any of this.
