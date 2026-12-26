# Photon Energy: Czech solar output from Czech sunshine (26 December 2026)

*Draft, not yet independently reviewed.*

**Verdict: not testable yet. The company's website needs a ruling from the owner, or the company's permission.** Its monthly reports are the only place found so far with the figure to forecast. Its terms ask for written approval for any use "which is not allowed", without saying what is allowed. No monthly report was opened, no sunshine was downloaded and no forecast was made. **This says nothing about whether the idea works.**

**The question.** Photon Energy (Warsaw, ticker PEN) owns solar plants and prints each month how much power they made, with a subtotal for Czechia. Can Czech sunshine give that subtotal before the report, which comes 10 to 17 days after the month ends?

## Gap 1, the sunshine data: closed

The Czech weather office (CHMI) has a [licence page](https://www.chmi.cz/vylou%C4%8Den%C3%AD-odpov%C4%9Bdnosti), linked at the foot of its site. It says its products "available on these web pages" are under Creative Commons 4.0 CC-BY: they may be shared and changed if CHMI is named as the source (our translation).

- The robots file of www.chmi.cz blocks only search and staff pages for scripts like ours. opendata.chmi.cz has none (404).
- One small gap: the page speaks of "these web pages", and the data sits on the sister server opendata.chmi.cz, which carries no licence note. No ban was found.
- CHMI's own [description](https://opendata.chmi.cz/meteorology/climate/Klimatologicka_data_popis.pdf) says monthly files for a finished month are loaded at the start of the next month, and rewritten two months later after checks. So a past test would use checked figures, not the first ones.

## Gap 2, the monthly reports: open

**The company's own site.** The robots file sets no limits. The [reports page](https://ir.photonenergy.com/reports) lists the monthly reports, the newest for November 2026. The [terms](https://ir.photonenergy.com/privacy-policy) say:

> "The contents published on the Website are protected by copyright or any other Intellectual Property law. Each use of the contents and information on the Website which is not allowed shall require the prior written approval of Photon Energy N.V. or respective owners of the copyright."

- It does not mention scripts and is not a plain ban. It may only repeat what copyright law says anyway.
- It has no exception for private use, so the owner's private-use ruling of 25 December does not clearly cover it.
- Two earlier tests met similar wording. PrairieSky's was left for a ruling. Expeditors' was judged afterwards to need the company's agreement. We took the same strict reading here.

**Quartr.** It has no monthly reports. It has 11 quarterly reports, from January to March 2024 up to July to September 2026. One was opened ([January to March 2024](https://web.quartr.com/m/documents/1968751)):

- It prints Czech output and the company's projection **for the quarter**, not by month.
- Monthly Czech output appears only as a bar chart. The numbers in Quartr's text are rounded guesses read off the bars, so they cannot be used as reported figures.
- Quarters instead of months would give 11 countable periods. Twelve are needed. The first two months of each quarter are also already in print by then.

**Poland's official notice service** (espiebi.pap.pl) answered our robots request with a bot-check page. We stopped after that one request.

## Something the plan got wrong

The plan took the Czech plants as constant at about 10 MW. The report for early 2024 lists 11 Czech plants with **15.0 MW**; the checker's note gives 10 MW for autumn 2026, with only 0.35 MW sold in Czechia in 2026. So about 4.6 MW left the list in between, and we have not found out when or why. Any test must scale to the plants owned each month. The report's table by plant would allow that, if the monthly reports have one too.

## What it would be worth

Limited. Czechia was about 21% of group revenue in July to September 2026 (checker's note: 5.9 GWh at 692 euros, out of 19.1 million euros). Czech plants mostly earn fixed support prices, so output turns almost directly into revenue. But being right about a 10% swing in Czech output in a summer quarter is worth about 0.4 million euros, or 2% of group revenue. The rest of the company moves for other reasons: plants bought and sold, Romanian licences, Hungarian prices and its bond talks.

## How to reopen it

1. **A ruling.** The owner decides that the wording above does not bar private reading by a slow script. This is the quickest way.
2. **Permission.** Ask Photon Energy's investor relations. Draft: "May a slow script (one file every 10 seconds) download your monthly reports from January 2016 to today, and each new one, for private, non-commercial research? The files would stay on my computer. I would publish only my own accuracy scores and credit you."

Up to 83 months outside 2020 to 2023 would then be countable, if every report can be opened and has a Czech subtotal. That is unverified. The next live forecast would be **December 2026**: sunshine is out in early January, the report is due in mid-January.

## Figures seen, for a later test

- Czech output, projection and year-on-year change for January to March 2024, in total and by plant.
- The chart's rounded readings of Czech output for January, February and March of 2015 to 2024. Mark these 30 months as partly seen, and score with and without them.

## Slips

- The home page, site maps and a list of article titles on the company's sites were read before its terms, which sit under "Privacy Policy".
- The request for the reports page was queued in the same command as the terms, so it went out before the terms were read. It gave a list of files; none was opened.

Every request is in `requests_log.csv`; the times of the Quartr calls are approximate. No rules file or scorer was written, because the test never started.

Forecasts of a reported figure, not investment advice.
