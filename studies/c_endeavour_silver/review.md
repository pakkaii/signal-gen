# Independent review: Endeavour Silver, revenue from ounces sold

The reviewer did not write the test and scored it with their own code (`review.py`, written from the frozen text without using `score.py`; output in `out_review.txt`). "Miss" is the average miss in percent of the actual figure. Counts are for quarters outside 2020 to 2023. The hardest simple forecast is last quarter's revenue.

## Verdict: not "worth building" yet. Not testable until the owner rules on the evidence.

The formula works and the arithmetic is right. The problem is how the early ounces were obtained.

| If the owner decides that | Counted quarters | Won | Miss, ours v hardest | Verdict |
|---|---|---|---|---|
| Only opened pages from permitted places count | 1 at most | | | **not testable** (12 needed) |
| Search summaries count, but not those from barred, refusing or unnamed sites | 7 | 7 | 3.0 v 12.8 | **not testable** |
| The same, with unnamed sites added | 12 | 11 | 3.4 v 14.2 | caution at best |
| All search summaries count, clearly early release only | 20 | 19 | 3.0 v 14.3 | **build with caution** |
| All 26 count, as the study does | 26 | 24 | 2.8 v 14.8 | **build with caution** |

**Why caution and not a pass, even on the last two lines:** revenue of all of the last 8 quarters had been read before the rules were fixed. The protocol does not treat such quarters as a clean final test. The ratio also became less steady after the Kolpa purchase, and the company is being bought.

## 1. Rescoring

It reproduces. All quarter rows and all main averages agree with `out_first.txt`: 51 comparisons, no differences.

**What the ounces do and what the ratio does.** Ounces x price without the ratio wins the same 24 of 26 (3.5% miss). Our formula beats that plain version in only 14 of 26. Before the last 8 the plain version is better (1.4% against 2.1%). The ratio helps only since the last quarters of 2024 (4.4% against 8.1%). This does not weaken the idea, but it is close to counting the answer.

## 2. Where the early ounces come from (the main question)

**From this folder alone, none of the 26 is proven.** It holds links and short notes, but no excerpt was saved. The table below therefore rests on the tester's own work log, kept outside the folder. The "excerpts" in it are summaries written by the search tool, not the text of a page.

| Class | Quarters | Which |
|---|---|---|
| **(a)** Reported as coming from the early release or a named copy, in a search that did not name the figure | **20** | the rest |
| **(b)** At least one metal could come from a later paper, or from a search that named the figure | **6** | Jul-Sep 2015, Oct-Dec 2015, Apr-Jun 2017, Oct-Dec 2019, Oct-Dec 2024, Jan-Mar 2025 |
| **(c)** Nothing found in the log | **0** | |

- **Two of the 20 prove themselves:** April to June 2025 and April to June 2026. Their figures differ from those printed later (1,477,197 against 1,455,680, and 2,086,717 against 2,054,108 ounces of silver). July to September 2025 nearly does: the summary gives a nine-month total that the later paper changed.
- **Four of the 20 are weaker:** October to December 2017 (garbled table), January to March 2019 (silver from a German reprint), January to March 2024 (silver seen only as "about 1.76 million"; the exact figure is from the later paper) and October to December 2025 (one metal not named). Without them: 15 of 16 won, 3.2 v 13.1.
- **The worst of the 6 is July to September 2015.** Two searches said ounces sold were not in the original release.
- **Nothing suggests the figures are wrong.** In most quarters the early and later figures are equal, so a mix-up would not change the score. What is unproven is that the ounces were in print on the forecast date.

**Could permitted places confirm them? No.** Quartr holds one early production release, for April to June 2022, which is not a counted quarter. A search there for each counted figure finds only results releases, yearly reports and later slides. The SEC list of filings (data.sec.gov) proves that a filing was made on each date, not what it says.

## 3. Was the access acceptable? In my view, no.

The brief says: "Never repeat or go round a refusal", and "No www.sec.gov documents".

- **MarketScreener** refused our request (403) when its robots file was asked for. After that, 27 searches were limited to short lists of sites that included it.
- **www.sec.gov:** 35 searches were limited to lists that included it. At least 11 counted quarters rest on what the search tool read there.
- **The company's site** bars scripts. Its pages came up in early searches; most later searches blocked it.
- No refused page was opened by the tester. The search tool was the way round. In good faith one can say that a search result is public. But aiming searches at a site because its pages may not be opened gets the same content by another road.

**Without these sites** 7 quarters are left, or 12 with those where the tool did not say which site it read. The terms of the remaining sites were not checked either. **The revenue has the same problem in part:** the first three quarters of each year from 2014 to 2019 come only from sec.gov excerpts. Of the 12 quarters, 8 have both revenue inputs from Quartr (7 of 8 won, 4.0 v 16.7).

In fairness, the frozen file said openly that search excerpts would be accepted, and `results.md` said so too. But a study cannot relax the brief for itself.

The owner should decide this. It affects any other study that used search excerpts in the same way.

## 4. Order of work and what was already known

Rules and scorer (02:32:33), inputs (02:37:54), first score (02:38:04), write-up (02:39:18). None of the frozen files, inputs or first score was changed afterwards. There was no amendment.

- **Last 8:** the frozen file admits that revenue was seen for 7 of them. The log shows the eighth, October to December 2024 (42.2), and also July to September 2024 (53.4). For at least 4 of the 8 both ounces and revenue were known: October to December 2024, both middle quarters of 2025, and July to September 2026.
- **How much it matters:** some. The formula has nothing fitted, and the frozen file says no forecast with public prices was worked out. On the 11 counted quarters whose revenue is not in the log before the rules, it wins 11 of 11 (2.2 v 10.0).
- **No clean confirmation will come.** The protocol asks for four fresh quarters. Only one or two more may be reported.

## 5. Inputs against the documents

- **Revenue:** 16 counted quarters read in Quartr (every October to December quarter, and all from January 2024). All match, as first printed.
- **2015:** the year does not add up because of a likely misprint. October to December 2015 was printed as 42.7. The company's own ounces x selling prices give 42.0, and a year later it printed 41.9. Using the first-printed 42.7 is right. With 41.9, January to March 2016 turns from a win to a loss: 23 of 26.
- **Before or after smelting charges:** changed by the 2020 year-end results. No counted quarter compares one kind with the other. The difference is about 3.5% for 2019 (121.7 against 117.4), not 1% to 2%.
- **By subtraction:** July to September 2019 (28.6) is a counted quarter whose printed figure was never read. It fits the printed growth of -24%. July to September 2014 is used only in year-ago rivals.
- **Dates:** all 49 filing numbers match the SEC list. October to December 2019 has no link to its early release. The lead is 20 to 60 days, 28 in the middle.
- **Prices:** plain averages of the three monthly prices in the World Bank file, correctly worked out. The earliest forecast is on the 8th of the month; the file usually comes out around the 2nd working day. Only today's version is held, so later corrections could be inside it.

## 6. How fragile is it?

- **Not narrow in numbers.** It takes 6 lost wins to drop below 70%. Only one win is by less than 1 point (July to September 2018, by 0.2).
- **Recent quarters are weaker:** 5.4 v 19.7 since Kolpa joined, against 2.0 v 13.4 before.
- **The takeover is confirmed:** First Majestic, 16 December 2026, 0.752 of its shares for each share, closing expected April to June 2027.
- **No live use for now.** The next early release cannot be read by script from a permitted place either.

## 7. Corrections made in results.md

- A note at the top with this verdict. The author's short answer stays below it.
- The search summaries were not saved.
- The size and date of the change in smelting charges.
- The likely cause of the 2015 mismatch.
- All of the last 8 revenues were known before the rules.
- Searches were limited to lists that included MarketScreener and sec.gov.
- No permitted way exists yet to read the next early release.

## 8. What would settle it

- **Best: written permission from Endeavour Silver** (investor relations) to read the production releases on edrsilver.com, or the releases sent as files. The 26 needed are those of July 2015 to January 2020 and April 2024 to October 2026. The results releases for the first three quarters of 2014 to 2019 should be asked for too.
- **Or the owner opens the filings by hand** on sec.gov and saves them. The links are in `ounces.csv`, except October to December 2019.
- **And a ruling:** may search summaries of sites that refuse scripts be used as evidence?

As few quarters are left before the takeover, asking may not be worth the effort for a live forecast.
