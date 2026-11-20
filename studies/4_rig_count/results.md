# Study 4: Does the rig count still lead oil and gas output?

## 1. Verdict

**Weak.** From 2012 to 2018, rig changes clearly led oil output, by about 6 to 9 months. From 2019 the link mostly fades for oil. For all US crude it is gone: rigs explain 3% or less of later output change at every delay. In the Permian a faint link remains. It still holds in the gas basins (Haynesville, Anadarko).

## 2. What was tested

Does the % change in active rigs over 3 months predict the % change in production 3, 6, 9 and 12 months later? And is that link weaker in 2019 onward than in 2012 to 2018?

I tested the Permian first (West Texas and New Mexico, oil). Then I tested all seven EIA shale regions, and the whole US through August 2026. A **rig** is a drilling rig at work drilling new wells.

## 3. Data used

- **Baker Hughes rig count, published by EIA** (CSV Name "Baker Hughes rig count"), from two places:
  - Monthly rigs by region, from EIA's Drilling Productivity Report file, Jan 2007 to Apr 2024: https://www.eia.gov/petroleum/drilling/xls/dpr-data.xlsx
  - US oil-directed and gas-directed rigs (E_ERTRRO_XR0_NUS_C, E_ERTRRG_XR0_NUS_C), to Sep 2026: https://www.eia.gov/dnav/pet/hist_xls/E_ERTRRO_XR0_NUS_Cm.xls and E_ERTRRG_XR0_NUS_Cm.xls
- **EIA production**, keyless files from the agency behind CSV Name "EIA open data". The exact URLs are not in the CSV.
  - Oil and gas production by region, and new-well output per rig, from the same dpr-data.xlsx. Used to Dec 2023.
  - US crude field production, kb/d (MCRFPUS2), to Aug 2026: https://www.eia.gov/dnav/pet/hist_xls/MCRFPUS2m.xls
  - US dry gas production (N9070US2), to Aug 2026: https://www.eia.gov/dnav/ng/hist_xls/N9070US2m.xls

I did not use the Baker Hughes site itself, because it refused the script (HTTP 403). The regional file stops in mid-2024 because EIA ended the report. Its newest months are model estimates, so I dropped production after Dec 2023.

## 4. Method

1. **Rig change:** rigs this month ÷ rigs three months earlier, minus 1.
2. **Output change:** output h months later ÷ output now, minus 1, for h = 3, 6, 9 and 12.
3. **Fit:** a straight line through the two changes.
   - **Slope:** % output change per 1% rig change.
   - **R2:** share of the swings in output change that rigs explain, from 0 (none) to 1 (all).
   - **t:** slope divided by its uncertainty, corrected for overlapping windows. Above about 2 is unlikely to be chance.
4. **Periods:** a window counts in a period only if all its months fall inside it. "Ex 2020-23" drops every window that touches 2020 to 2023.
5. **Peak lead:** the delay at which 3-month rig changes best match 3-month output changes, measured by correlation (how closely two series move together, from -1 to 1).
6. **Product per region:** oil for Permian, Bakken, Eagle Ford and Niobrara; gas for Anadarko, Appalachia and Haynesville.

## 5. Results

**Table 1. Permian oil (one-day test) and US crude. Each cell is R2, with the slope in brackets.**

| Period | 3 mo | 6 mo | 9 mo | 12 mo | Peak lead |
|---|---|---|---|---|---|
| Permian 2012-18 | 0.13 (0.08) | 0.31 (0.19) | **0.37 (0.31)** | 0.37 (0.39) | 7 mo |
| Permian 2019-23 | 0.01 (0.03) | 0.11 (0.13) | **0.16 (0.18)** | 0.06 (0.11) | 0 mo |
| Permian 2012-23 ex 2020-23 | 0.12 | 0.30 | 0.37 | 0.37 | |
| US crude 2012-18 | 0.22 (0.10) | 0.33 (0.19) | 0.33 (0.26) | 0.36 (0.34) | |
| US crude 2019-26 | 0.00 (0.00) | 0.01 (0.03) | 0.03 (0.06) | 0.02 (0.06) | 0 mo |
| US crude 2019-26 ex 2020-23 | 0.10 | 0.04 | 0.02 | 0.13 | |

**Statistical strength (t):**
- Permian 2012-18: 3.3 to 5.3 at all four delays.
- Permian 2019-23: 0.9 to 3.0.
- US crude 2019-26: 1.1 or less at every delay.
- US crude 2019-26 ex 2020-23 rests on only 17 to 32 windows.

**What this means in practice:**
- In the Permian, 2012-18, a 10% rise in rigs meant about 3.1% more oil 9 months later. From 2019 it meant about 1.8%.
- Allowing for output's own recent trend, rigs still add a little in the Permian after 2019: 9-month R2 rises from 0.04 to 0.29. For US crude the gain is smaller, 0.05 to 0.14.

**Why the link weakened:**
- New-well oil output per Permian rig rose from 118 bbl/d (2012) to 695 (2018) and 1,171 (2023).
- US oil rigs fell from 774 (2019 average) to 427 (2026), yet crude output rose from 12,332 to 13,789 kb/d.

**Table 2. R2 of output change 9 months later, by region**

| Region (product) | 2012-18 | 2019-23 | 2012-23 ex 2020-23 |
|---|---|---|---|
| Permian (oil) | 0.37 | 0.16 | 0.37 |
| Bakken (oil) | 0.29 | 0.03, slope negative | 0.28 |
| Eagle Ford (oil) | 0.09, not significant | 0.03 | 0.08 |
| Niobrara (oil) | 0.36 | 0.24 | 0.33 |
| Anadarko (gas) | 0.23 | 0.39 | 0.22 |
| Haynesville (gas) | 0.30 | 0.29 | 0.27 |
| Appalachia (gas) | 0.00 | 0.02 | 0.00 |
| **All seven pooled** | **0.19** | **0.07** | 0.17 |
| US dry gas (2019-26) | 0.43 | 0.29 | 0.38 |

For the pooled regions, the 2019-23 R2 is 0.07 or less at every delay. The slope fell from 0.31 to 0.09. Removing 2020 to 2023 does not rescue the recent link. It only leaves mostly pre-2020 data.

## 6. What this means for the company ideas

- **Helmerich & Payne:** build with caution. Its revenue is the rig count itself, which is public every week. This link adds no edge.
- **Patterson-UTI:** build with caution, for the same reason. Its frac work follows completions, not rigs.
- **Halliburton:** skip as a rig-led idea. US completions and output no longer follow rigs closely, and the company is global.
- **Liberty Energy:** build with caution. It would need a frac-crew signal, which this study did not test.
- **Diamondback Energy:** skip. The Permian rig link is weak now (R2 0.16 at best), and company guidance already gives its plans.
- **Permian Resources:** skip, for the same reason.

## 7. Limits and next steps

- **Regional rigs stop in April 2024.** The project owner could download the Baker Hughes rigs-by-basin file by hand in a browser to extend the regional test.
- **A free EIA API key** (needs registration, so not used) would add regional production after 2024.
- **Regional production is partly EIA's own estimate.** The national crude series comes from a separate survey and agrees with the main finding.
- **2012-18 is dominated by the 2014-16 price crash.**
- **Next step:** test completions instead of rigs: EIA counts of wells drilled but not yet completed, or frac crews. These are likely the better signal now.
