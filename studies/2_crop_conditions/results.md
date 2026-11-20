# Study 2: Do crop conditions predict production?

## 1. Verdict

**Weak.** In Iowa, the one-day test, the July corn rating explains only 22 to 33% of yield's distance from trend. Nearly all of that comes from the 2012 drought: without 2012 it explains 5%. The link does hold without 2012 in Illinois and Nebraska, and partly for the US as a whole. Drought grades alone add little outside 2012.

## 2. What was tested

When corn was in poor shape around flowering (weeks ending 5 July to 4 August), how far below trend did final yield fall? Corn, 2000 to 2025. Iowa first, then Illinois, Nebraska and the US total.

## 3. Data used

- **USDA NASS weekly Crop Progress reports**: corn condition by state (% very poor to excellent). All 230 July and August reports, 2000-2025. Taken from the ESMIS archive of the USDA National Agricultural Library, https://esmis.nal.usda.gov/publication/crop-progress. This is an outside source carrying the same data as the CSV's **USDA NASS Quick Stats**.
- **USDA NASS Crop Production Annual Summary**: final corn yield by state and US, in bushels per acre, latest revision, 1992-2025. Also from ESMIS (outside source), https://esmis.nal.usda.gov/publication/crop-production-annual-summary.
- **US Drought Monitor** (CSV Name): weekly DSCI, 2000-2025, by state and for the lower 48 states, from https://usdmdataservices.unl.edu/api/. DSCI is a drought score from 0 (none) to 500 (all land in the worst grade).
- **USDA PSD Online** (CSV Name): US corn yield, used only as a check, from https://apps.fas.usda.gov/psdonline/downloads/psd_grains_pulses_csv.zip. It agrees with NASS to within 0.7 bushels in every year.
- **NASA GLAM greenness was not used.** It is an interactive map with no documented download. The share of the crop rated good or excellent stands in for it.

## 4. Method

1. **Condition.** For each year, average the share of corn rated good or excellent ("G/E") over the 4 or 5 reports in the window. Also take the last July report on its own.
2. **Drought.** Average the drought score over the same weeks.
3. **Yield gap.** Express yield as % above or below trend, in two ways:
   - **Trailing**: a line through the previous 10 years, which is what was knowable at the time.
   - **Full**: one line through 2000-2025.
4. **Fit.** Fit a straight line of yield gap against G/E, and against drought. R² is the share of year-to-year differences the line explains, from 0 to 1.
5. **Robustness.** Repeat without 2020-23, without 2012, and without each region's three worst years.
6. **Forecast test.** From 2008 on, fit only on earlier years, predict the next year, and compare the error with simply assuming "yield = trend".

## 5. Results

**Iowa: R² of yield gap on July condition**

| Signal, trend | All 26 yrs | No 2020-23 | No 2012 | No 2012, 2020, 2010 |
|---|---|---|---|---|
| G/E, trailing | 0.22 | 0.36 | 0.05 | 0.12 |
| G/E, full | 0.33 | 0.46 | 0.05 | 0.11 |
| Last-July G/E, full | 0.39 | 0.49 | 0.06 | 0.12 |
| Drought score, trailing | 0.22 | 0.25 | 0.07 | 0.09 |

- **2012:** G/E averaged 31% and yield came in 22% below trend.
- **2020:** G/E was 80%, yet yield came in 16% below trend. The damage came after the window, from the August windstorm. That miss is why Iowa looks better without 2020-23.
- **Slope:** each 10 points of G/E is worth about 3.7% of yield.
- **Forecast test:** average miss of 7.6 points using G/E, against 7.7 from trend alone, so G/E adds almost nothing.

**Other regions: R² on window G/E (full / trailing trend), and forecast-test average miss**

| Region | All yrs | No 2020-23 | No 2012 | No 3 worst | Miss: G/E vs trend |
|---|---|---|---|---|---|
| Illinois | 0.68 / 0.58 | 0.71 / 0.64 | 0.55 / 0.43 | 0.51 / 0.31 | 9.7 vs 11.5 |
| Nebraska | 0.68 / 0.39 | 0.69 / 0.41 | 0.60 / 0.28 | 0.54 / 0.16 | 6.4 vs 6.2 |
| US | 0.65 / 0.51 | 0.68 / 0.59 | 0.35 / 0.31 | 0.22 / 0.27 | 5.6 vs 7.1 |

- **Drought without 2012:** the drought score explains 0.11 in Illinois, 0.30 in Nebraska and 0.07 for the US (full trend).
- **2020-23:** dropping these years changes little outside Iowa.

**Reading it.**
- The rating reliably flags disasters.
- In Illinois it also ranks ordinary years. The rank correlation there is about +0.8; it shows whether good-rating years are also good-yield years, from -1 to 1. Iowa's is +0.3.
- In the honest forecast test, it beats "assume trend" only in Illinois and the US, by 1.5 to 2 points.

## 6. What this means for the company ideas

- **GrainCorp**: build with caution. Untested in eastern Australia, and Iowa shows the link can rest on one disaster year.
- **Sao Martinho**: skip for now. It grows sugarcane, a different crop; Brazil has no weekly rating like this; and greenness could not be scripted.
- **SLC Agricola**: build with caution. Its Brazilian states need their own test, and no free weekly rating was found there.
- **Adecoagro**: build with caution, for the same reason. It also depends on greenness, which needs a manual export.
- **The Andersons**: build with caution. Its region resembles Illinois, where the link is strongest, but handling volumes and margins are a step away from yield.
- **Bunge**: build with caution. The US link is moderate, and crush volume depends on margins and on Bunge moving work between countries.
- **Vylor**: skip as a yield play. Seed sales follow acres planted, not yield.

## 7. Limits and next steps

- **NASS Quick Stats.** Keyless bulk files exist at https://www.nass.usda.gov/datasets (crops file 1.1 GB, dated 19 Nov 2026). Both NASS sites' robots.txt says "Disallow: /", so no script pulls them. A free Quick Stats API key, or a hand download by the owner, would add county data.
- **Greenness.** NASA GLAM, the study's preferred signal, is untested. It would need a manual export for Iowa.
- **Sample size.** Only 26 years, so one odd year moves every number.
- **Timing.** Ratings are public every Monday, and USDA's August forecast already uses them. Any edge comes from interpretation, not access.
- **Next steps.** Test soybeans (key month: August), and an acre-weighted model across all states.
