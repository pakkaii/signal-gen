# Signal Generator

Can free, public data forecast a listed company's reported results before the company reports them?

This repository holds 343 forecasting ideas built from a list of 578 free data sources. Seven of them were then tested on real data. Most ideas remain untested. Of those tested, the signals that measured a company directly, such as a chain counting its own stores, worked far better than signals measuring a whole market. Where a signal failed, the cause was usually one of six patterns, set out under [Why ideas failed](#why-ideas-failed).

Findings as of 20 November 2026. Nothing here is investment advice.

## Findings in brief

- **Store counts from public store-finder scrapers worked for 11 of 58 chains.** For these 11 the weekly count beat a simple forecast of the openings each company later reported in at least three quarters out of four. It was also known 16 to 45 days before the company published. Ross Stores won 14 of 14 quarters and Burlington 10 of 10.
- **Store counts failed for 28 of the 58 chains.** Either they did no better than the simple forecast, or the company published its own count within days. Twelve more were mixed, five had too few quarters to judge and two could not be tested. The most common cause was the scraper itself: it froze, changed scope or dropped stores, and nothing in its own data showed it.
- **Market-wide signals were mostly weak.** Five of the six market studies found little or no link, and the sixth explained the price level but not its timing. In four, most of the link came from the 2020 to 2023 crisis years or from one disaster year.
- **A signal that only confirms what a company already announced is worth nothing.** Neste's refinery shutdowns showed clearly in port traffic, but every one had been announced months earlier.
- **Failed ideas are now demoted.** A failed test subtracts 4 points from an idea's score and a "caution" result subtracts 1, so the ranking in `ideas.csv` reflects the evidence.

## What we did

1. **Gathered ideas.** We started from a list of 578 free data sources in 20 categories (`open-signal-sources.csv`). Each idea pairs one or more sources with one listed company and one figure that company reports.
   - Only sources whose cost is Free, Free account or Freemium were used.
   - Each idea was checked against the source's own "Watch out for" and "Terms" notes.
   - Tickers, reporting dates and company events were checked by web search, and anything not confirmed is marked "unverified".
2. **Scored and ranked them.** Each idea has five scores from 1 to 5:
   - **lead:** how many days before the company's own release the signal is known;
   - **share:** how much of the company the signal covers;
   - **quarters testable:** how much history there is to test on;
   - **access** and **ease:** how easy the data is to get and use.

   An exposure flag marks ideas where the signal covers only a small part of the company. A lead flag marks ideas where the company reports first.
3. **Wrote build pathways.** A short, step-by-step plan for each idea is in the `pathways*.md` files.
4. **Rejected only what could not be built.** 81 ideas were set aside at first; 72 came back when the rule changed to "reject only ideas that need paid data, involve an unlisted company, or are impossible with free data". The 9 that stay rejected are in `rejected.csv` with reasons.
5. **Tested on real data.** We ran six market studies and a store-count test on 58 chains, all on free data. Each test has its own folder under `studies/`, with the scripts that downloaded and analysed the data and a plain-language `results.md`.

## What the tests found

| Test | Question | Verdict | Why |
|---|---|---|---|
| 1. Pests and diseases | Do outbreak reports move commodity prices? | Weak | Months with heavy bird flu hen losses were followed by egg prices up 15.4% over 3 months, against 0.5% otherwise, but the effect is not reliable without 2022-23. First detections predicted nothing. Swine fever had no reliable effect on pork prices. |
| 2. Crop conditions | Does July crop condition predict corn yield? | Weak in Iowa, useful nationally | It explains 65 to 68% of yield misses for Illinois and the US, and 35 to 55% without the 2012 drought. In Iowa it explains only 5% without 2012. |
| 3. Gas storage | Does how full European gas storage is explain gas prices? | Level yes, timing no | Outside 2020-23 the storage gap explains about half the price level (R² 0.45), but none of the month-to-month moves. |
| 4. Rig count | Do drilling rigs still lead oil output? | Weak since 2019 | Rigs led output by 6 to 9 months in 2012-18. Since 2019 they explain 3% or less of US crude output changes, because each rig now drills far more. |
| 5. German truck toll | Does truck mileage track industrial production? | Weak | The monthly correlation is -0.02 without 2020-23, and mileage adds nothing beyond a standard business survey. |
| 6. Baltic shipping | Do drops in tanker traffic reveal refinery problems? | Not supported | Tanker calls at Neste's main port fell 44 to 46% in each big shutdown, but all three were announced months ahead. |
| 7. Store counts | Does a chain's weekly store-finder count forecast the openings it reports? | Works for 11 of 58 chains | See below. |

R² is the share of the variation the signal explains (0 is none, 1 is all). A correlation near 0 means no link.

### Store counts in detail

All The Places scrapes the store finders of about 7,200 chains every week and publishes a count per chain, going back to November 2021. For each chain we compared:

- the change in its store-finder count over each quarter;
- against a simple forecast, "same openings as last quarter";
- with both checked against the net openings the company later reported (1,026 reported counts from the companies' own releases and filings).

**The 11 chains where it worked**

| Chain | Quarters the store finder won | Days before the company reports |
|---|---|---|
| Ross Stores | 14 of 14 | 19 |
| Burlington Stores | 10 of 10 | 26 |
| Fastned (charging stations) | 12 of 13 | 16 |
| Shake Shack | 11 of 12 | 36 |
| Outback Steakhouse (Bloomin' Brands) | 14 of 17 | 38 |
| B&M (UK) | 13 of 16 | 18 |
| McDonald's Japan | 12 of 15 | 40 (may be shorter; not checked) |
| Dollarama | 9 of 11 | 45 |
| Accor (hotels) | 11 of 14 | 27 |
| Action, owned by 3i Group | 7 of 8 | 39 |
| Sweetgreen | 8 of 10 | 40 |

Action counts as a pass, but its `ideas.csv` row (3i Group) is marked caution, because 3i publishes Action's store count close to its own results.

Twelve more chains were mixed, marked "build with caution": Dutch Bros, Portillo's, Wingstop, Papa John's, Lovisa, Chili's, Firehouse Subs, Domino's US, Ulta Beauty, Leslie's, El Pollo Loco and Natural Grocers. Several of them won only about half the quarters, but missed by about half as much on average.

Full results by chain are in [studies/store_counts/results.md](studies/store_counts/results.md).

## Why ideas failed

The failures fell into six patterns. Each shows something to check before trusting a free signal.

1. **The free data broke quietly.**
   - Dollar General's scraper sat frozen at 20,505 stores for over a year.
   - Wingstop's stopped picking up new restaurants in 2025.
   - TJX's added a whole region overnight, and Burlington's and Greggs' halved overnight.

   None of this shows in the scraper's own numbers; only comparing with the company's last reported figure reveals it. *Check:* every quarter, confirm that last quarter's signal matched what the company reported.
2. **The scope of the signal and the reported figure differed.**
   - Wendy's scraper includes US territories and, from 2026, international restaurants.
   - Abercrombie's includes franchise stores the company does not count.
   - Dine Brands switched to reporting totals including international.

   *Check:* compare the levels, not just the changes, before testing.
3. **There was too little change to forecast.** Cheesecake Factory, Natural Grocers, Portillo's and Warby Parker open about one to three locations a quarter, so a single store listed a week early decides the result. *Check:* the signal is only useful when the change is large relative to the noise.
4. **The company reports too fast.** Dino Polska, Greggs, Domino's Pizza Group and Wetherspoon publish their own counts within days of the period end, so there is no lead to exploit. *Check:* find the company's earliest disclosure, including trading updates, before building anything.
5. **The signal only showed what was already public.** Neste's shutdowns were all announced in advance. *Check:* ask whether the signal tells you something the company has not already said.
6. **Crisis years carried the result.** In four of the six market studies, removing 2020 to 2023 (or the 2012 drought) made the link mostly disappear. A market-level link also often vanishes at company level, because of contracts and hedging. *Check:* always rerun without the crisis years, and test the company link separately from the market link.

## How the ranking works

`total` = lead + share + quarters testable + access + ease + test penalty.

| Test verdict | Penalty | Ideas |
|---|---|---|
| Passed | 0 | 10 |
| Caution | -1 | 29 |
| Too few quarters to judge | 0 | 4 |
| Not testable | 0 | 1 |
| Failed | -4 | 42 |
| Failed: no lead | -4 | 3 |
| Not tested | 0 | 254 |

The penalty is worked out automatically from the `test result` column (see `test_verdict` in `build/build_ideas.py`). Ties are broken by the share score, then by name. The top untested ideas outrank the passed ones because they score higher on the five measures. A pass confirms an idea works; it does not add points.

## What is in this repository

| Path | What it is |
|---|---|
| `ideas.csv` | All 343 ideas, ranked, with scores, flags, test verdict and test result |
| `rejected.csv` | Ideas set aside, with the reason and whether they came back |
| `pathways.md`, `pathways_batch2.md`, `pathways_batch3.md`, `pathways_batch4.md`, `pathways_rest.md` | Short build plans for the ideas |
| `market_studies.md` | The six market studies as designed |
| `studies/SUMMARY.md` | One-page summary of all seven tests |
| `studies/<test>/` | Scripts (`get_data.py`, `analyse.py`) and `results.md` for each test |
| `studies/store_counts/data/reported_*.csv` | Reported store counts collected from company releases and filings, each with its source link |
| `studies/store_counts/data/summary.csv` | Per-chain results of the store-count test |
| `ASSUMPTIONS.md` | Choices made, terms questions and company events found along the way |
| `build/` | The scripts and idea data that generate `ideas.csv` and the pathways files |
| `open-signal-sources.csv` | The source list the ideas are built from |

## How to rerun

Requires Python 3.12 or later.

```
python -m venv .venv
.venv/Scripts/pip install pandas scipy xlrd openpyxl matplotlib   # on macOS or Linux: .venv/bin/pip
python build/build_ideas.py                # rebuilds ideas.csv
python build/merge_writeups.py             # rebuilds the pathways files
```

For the store-count test:

```
.venv/Scripts/python -I studies/store_counts/get_panel.py
.venv/Scripts/python -I studies/store_counts/series.py
.venv/Scripts/python -I studies/store_counts/analyse.py
```

Each market study has its own `get_data.py` and `analyse.py`. Downloaded data is not included in this repository (see below), so run `get_data.py` first.

## Data and terms

- **Downloaded third-party data is not committed.** That covers USDA, EIA, Eurostat, World Bank, FRED, IMF PortWatch and the raw All The Places statistics files. Each study's `get_data.py` fetches it again from the original source, so each provider's terms stay with that provider.
- **All The Places** data is public domain (CC0). The weekly series derived from it are included.
- **Reported store counts** are facts taken from company releases and filings, and each row links to its source.
- **Sites that blocked or discouraged automated access were not scripted** (Baker Hughes, the ifo institute, USDA NASS); free alternatives were used and are named in each `results.md`.

## Caveats

- **Spot-checked, not fully checked.** Reported counts and company facts were gathered by AI agents using web search. They were spot-checked, not checked value by value. Rows that could not be confirmed say "unverified".
- **Small samples.** The store-count results rest on 4 to 18 quarters per chain. Ten out of ten is unlikely by chance; eight out of ten is suggestive, not proof.
- **Openings are not revenue.** A good openings forecast matters most for chains whose growth comes mainly from new stores.
- **Most ideas are untested.** 254 of the 343 ideas have not been tested.
