# Sigma Lithium: do Brazil's customs exports forecast Sigma's quarterly tonnes sold?

## Verdict

**Promising but too few quarters to trust:** Vitória exports as sales beat "same as last quarter" in 9 of 12 quarters (miss 11,600 t against 15,300 t). But only 11 quarters fall outside 2020 to 2023, short of the brief's 12. Most of the edge comes from catching the late-2025 shutdown. In the seven normal quarters (2024Q1 to 2025Q3) the signal lost: it won 4 of 7 and missed by 25% of sales against 20%.

## What was tested

- **Figure:** tonnes of lithium oxide concentrate sold each quarter, 2023Q3 (first sales) to 2026Q3: 13 quarters, 12 of them forecast. From 2026Q1 Sigma also counts low-grade "fines" in tonnes of high-grade equivalent, so 2026 is on a new basis.
- **Signal:** monthly export tonnes from Minas Gerais through the Port of Vitória under customs codes (NCM) 25309010 "espodumênio" (spodumene) and 28252010 "óxido de lítio". Sigma's cargo moved to the second code in 2025. Code 25309090 ("other mineral matter") carries Sigma's by-products and fines. It held 32.4 kt at Vitória in 2023, matching the 32.5 kt of by-products Sigma reported, and 590 kt at US$65/t in 2026. It is kept out of the signal.

## Data used

- **Comex Stat (Brazil)** (a CSV Name): the keyless API `https://api-comexstat.mdic.gov.br/general`, 2018 to October 2026, by state, port and code. MDIC open data.
- **SEC EDGAR** (a CSV Name, SEC EDGAR APIs): 147 Sigma filings (6-K and 40-F) from 2023, all in text HTML with none image-only. Sources for each quarter are in `reported.csv` and for 37 interim releases in `interim_disclosures.csv`.
- **Outside, for publication dates only:** Correio Braziliense (September 2024 trade data released 4 October 2024), O Povo (July 2026 data released 6 August 2026), and the Vale study's dates. The API's own stamp says October 2026 was posted on 6 November 2026.

## Method

1. Sum the signal by calendar quarter.
2. Make three forecasts of the tonnes level:
   - **S:** "same tonnes as last quarter".
   - **A:** the quarter's exports, taken as sales.
   - **B:** exports times last quarter's ratio of sales to exports.
3. **Benchmark P:** the tonnes Sigma announced as loaded or sold in releases public by seven days after quarter end.
4. **Three versions in all.** Misses are absolute tonnes.

## Results

| Cut | Quarters | A wins | A miss | B wins | B miss | S miss |
|---|---|---|---|---|---|---|
| All (2023Q4-2026Q3) | 12 | 9 | 11,607 | 7 | 55,337 | 15,337 |
| Without 2020-23 | 11 | 8 | 10,697 | 6 | 58,417 | 14,307 |
| Normal running (2024Q1-2025Q3) | 7 | 4 | 12,794 | 3 | 24,622 | 10,750 |
| All except 2025Q4 and 2026Q1 | 10 | 7 | 11,692 | 5 | 64,114 | 11,182 |
| Last 8 (2024Q4-2026Q3) | 8 | 7 | 11,359 | 6 | 70,631 | 17,546 |

- **Correlation of quarter-on-quarter changes:** 0.71, or 0.76 from 2024.
- **Two quarters carry the edge:**
  - In 2025Q4 exports were zero and so were sales, while S missed by 48,626 t.
  - In 2026Q1 both forecasts were poor (A missed 22,366 t, S 23,600 t), because the new basis counts fines.
  - Without these two quarters A's average miss is no better than S's.
- **The sales-to-exports ratio is very unsteady:**
  - From 2023Q3 to 2025Q3 it ranged from 0.56 to 1.50 (mean 1.05) and moved 38% of its level each quarter, against 11% for Vale and 3.6% for Sands China.
  - It was 19 in 2026Q1, which wrecked forecast B in 2026Q2.
  - This is the cross-quarter pitfall. Sigma books "FOB port" sales of cargo still in the warehouse (8,700 t in 2024Q1, 17,270 t in 2024Q2), and a vessel can load in the next month (4Q23, 3Q25).
  - Over time it evens out: cumulative exports exceed sales by only 2.8% to the end of 2025.
- **Other producers:** of Minas Gerais concentrate exports from July 2023 to October 2026, Vitória carried 58.8%, Santos 27.9%, Ilhéus 11.9% and other ports 1.4%.
  - Ilhéus ships cargoes of about 9,000 to 10,500 t every one to eight months, likely CBL. Santos is likely AMG Brasil (Mibra mine). An Argus headline names Sigma and CBL in September exports; the article itself was blocked (403), so this attribution is not verified.
  - All-state exports were 32,579 t in 2025Q4, when Sigma sold nothing. Filtering to Vitória is essential.

## Lead

- **Signal ready:** each month appears on the 4th to 7th of the next month, so the quarter is complete about 8 days after it ends.
- **Sigma reports** 38 to 92 days after quarter end, which leaves a lead of 30 to 84 days (median 38).
- **But Sigma used to publish first.** From 2023Q3 to 2025Q1 it announced each vessel as it loaded.
  - Summed, these releases missed by 7,995 t, against 10,353 t for the signal (6 quarters with releases).
  - 4Q24 was flagged on 31 December 2024 ("about 240,000 t" of FY24 sales).
  - 1Q25 came exactly in an 8 May preview.
  - So for that era the verdict would be **no lead**.
- **Since 2025Q2** Sigma has published only production previews (9 July and 2 November 2026) and fines sales, not concentrate sales. The signal's lead is now real.
- **The 2026 suspension:** mine and plant halted from the week of 17 July to 21 August (state TAC), and again from 30 September to 5 October (federal ruling). Q3 production was 7,293 t. Exports (21,001 t) overstated sales (15,300 t).

## Limits and next steps

- Comex data are the current vintage, and monthly release dates were checked for only a few months.
- From 2026, sales include fines in high-grade-equivalent tonnes that customs records as physical tonnes at US$65/t. Converting fines by value might fix this, but it would be a new version.
- **Next step:** rerun after 8 to 12 more quarters on the 2026 basis, with the Vitória filter and forecast A only.

Files: `get_data.py`, `scan_filings.py`, `build_reported.py`, `analyse.py`, `analyse_output.txt`, `comparison.csv`, `reported.csv`, `interim_disclosures.csv`, `mentions.csv`.
