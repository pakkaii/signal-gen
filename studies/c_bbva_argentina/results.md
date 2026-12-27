# Banco BBVA Argentina: quarterly profit from the Spanish parent's earlier report

*Draft, not yet independently reviewed. 27 December 2026.*

## Verdict

**Not testable for now: the parent's terms of use forbid copying its reports.** Nothing was scored, so this says nothing about whether the idea works. It passed the first check (the profit is not already public) and stopped at the second (are we allowed to use the source?). It can restart if the parent, BBVA in Spain, says yes. What to ask for is below.

## The idea in plain words

Banco BBVA Argentina is a listed bank. About two thirds of it is thought to belong to BBVA, a large Spanish bank (its "parent"; the exact share was not checked). The parent reports first and prints, in euros, how much profit Argentina brought in. The Argentine bank reports its own profit, in pesos, a few weeks later. The idea is to turn the first number into the second.

## Check 1: is the bank's profit already public earlier? Passed, with one near miss

Argentina's central bank publishes a monthly book, "Información de Entidades Financieras", with the accounts of every bank. We opened the September 2026 book with all digits hidden. BBVA Argentina has its own page, with an income statement that adds up from the start of the year.

The table shows when the central bank's file for each quarter's last month was put on its site, against the day the Argentine bank reported.

| Quarter | Central bank file | Days after quarter | Bank's own report | Which came first |
|---|---|---|---|---|
| Jul-Sep 2018 | 3 Jan 2019 | 95 | 23 Nov 2018 | bank |
| Oct-Dec 2018 | 12 Mar 2019 | 71 | 11 Mar 2019 | bank, by 1 day |
| Apr-Jun 2019 | 26 Aug 2019 | 57 | 12 Aug 2019 | bank |
| Jul-Sep 2019 | 28 Nov 2019 | 59 | 7 Nov 2019 | bank |
| Oct-Dec 2019 | 5 Mar 2020 | 65 | 18 Feb 2020 | bank |
| Jan-Mar 2024 | 20 May 2024 | 50 | 22 May 2024 | **central bank, by 2 days** |
| Apr-Jun 2024 | 2 Sep 2024 | 64 | 22 Aug 2024 | bank |
| Jul-Sep 2024 | 29 Nov 2024 | 60 | 21 Nov 2024 | bank |
| Oct-Dec 2024 | 14 Mar 2025 | 73 | 5 Mar 2025 | bank |
| Jan-Mar 2025 | 17 Jun 2025 | 78 | 21 May 2025 | bank |
| Apr-Jun 2025 | 16 Oct 2025 | 108 | 20 Aug 2025 | bank |
| Jul-Sep 2025 | 17 Dec 2025 | 78 | 26 Nov 2025 | bank |
| Oct-Dec 2025 | 13 Mar 2026 | 72 | 4 Mar 2026 | bank |
| Jan-Mar 2026 | 4 Jun 2026 | 65 | 26 May 2026 | bank |
| Apr-Jun 2026 | 4 Sep 2026 | 66 | 27 Aug 2026 | bank |
| Jul-Sep 2026 | 3 Dec 2026 | 64 | 24 Nov 2026 | bank |

The parent reported July to September 2026 on 29 October, 29 days after the quarter. The central bank's quickest file took 50 days. So the central bank does not give the profit away before the parent does.

Limits of this table:

- The central bank dates are the web server's "last changed" times. A file that was replaced later was first posted earlier than shown. The long gap for April to June 2025 may be such a case.
- The bank's dates come from the idea's notes (a Quartr list). They were not checked again.
- The first two quarters of 2018 and the first of 2019 were not looked up.
- The central bank keeps its own accounting rules. Its profit may differ from the one the bank reports to investors. We did not compare them.

**A second early source, described only.** The central bank's files for the earlier months of a quarter can be out before the bank reports. The August 2026 file appeared on 5 November, 19 days before the bank's report and 7 days after the parent's. It covers two of the quarter's three months. This does not always help: the May 2026 file appeared on 27 August, the same day the bank reported. This source allows reuse (see below), so it could be a separate idea. It has not been tested, and it should get its own rules before anyone looks at its numbers.

## Check 2: may we use the parent's reports? Failed

The robots files (a site's instructions to scripts) of both BBVA sites allow the pages we would need. The terms do not. Both the investor site (shareholdersandinvestors.bbva.com/legal-notice/) and the main site (www.bbva.com/en/legal-notice/) say, "except when legally permitted or with the prior authorization of BBVA":

> "the User is expressly prohibited from any reproduction, processing"

The same sentence goes on to list extracting and reusing the contents. There is no exception for personal or private use. We stopped there and opened no report and no other page on either site.

The parent's report can also be read on Quartr, a paid service. The project's rule is that a paid service may not be the source of an early signal, so it was not used.

### The permission needed

- **From whom:** Banco Bilbao Vizcaya Argentaria, S.A. (BBVA), Investor Relations, in Spain. The contact is on the investor site's legal notice page.
- **For what:** to download by script, slowly, its public quarterly reports for 2018, 2019 and 2024 onward, plus the yearly accounts for the note on Argentina; to copy out the Argentina profit lines, the exchange rate used and the ownership share; to keep the files privately; and to publish only our own scores. Also one new report each quarter.

Spain's market regulator may hold copies of the same reports. We did not look at its site or its terms.

## Checks 3 and 4: not reached

These are still open:

- whether the parent prints the Argentina line in every report;
- the parent's report dates before October 2026, and so the true lead. The one known lead is 26 days (29 October to 24 November 2026);
- how many quarters can be counted. The idea's notes say up to 19 outside 2020 to 2023; at least 12 are needed;
- which euro-peso rate the parent uses, and its share of the bank in each year;
- how to treat 2018 and 2019, when the two sides may have used inflation accounting from different dates. (Inflation accounting restates old pesos into today's pesos, because prices rise so fast.)

If the test does go ahead, much of any success would be plain arithmetic: the parent has already printed most of the answer in another currency. An investor could still learn something, because the bank's own number comes weeks later and differs through exchange rates, inflation and accounting rules.

## Figures seen before any rules were fixed

The idea's notes quote the parent's Argentina profit for July to September 2026, for nine months of 2026 and for nine months of 2025, and the bank's profit for July to September 2026 and for nine months of 2026. Any later test must mark July to September 2026 as seen on both sides. No other profit figure was seen here.

## Sources and terms

- **Banco Central de la República Argentina (BCRA):** its robots file allows these pages. Its legal notice (December 2025) allows reuse for information, education or study if the source is named and the meaning is not changed; commercial use needs permission. The owner ruled this project is private use. The files stay on this computer and are not published.
- **BBVA:** robots file and terms page only, on two sites.
- Every web request is in `requests_log.csv`. `bcra_dates.py` reads the posting dates. `layout.py` shows the central bank's page with digits hidden (first turn the pdf into text with pdftotext).

No forecast was made, so no rules were frozen.

Forecasts of a reported figure, not investment advice.
