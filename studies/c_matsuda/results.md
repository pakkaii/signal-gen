# Matsuda Sangyo: precious metals revenue from metal prices in yen (25 December 2026)

**Question.** Matsuda Sangyo (Tokyo 7456) recycles precious metals from electronics and has a smaller food business. Can public metal prices and the yen rate give its quarterly precious metals revenue before it reports?

**Verdict: not testable for now.** Two things stopped it, and nothing was scored:

1. **The company's website.** Its Japanese terms ask that nothing be copied without permission, for any purpose. The older quarterly notices could only come from there.
2. **Too few quarters elsewhere.** Quartr has 14 quarters, April to June 2023 up to July to September 2026. Only **11** fall outside 2020 to 2023, and the rule asks for at least 12.

This says nothing about whether the idea works. No forecast was made and no results document was opened.

## The website's terms

Robots file: no restrictions. The two language versions of the terms disagree.

| Page | Deciding words |
|---|---|
| [Japanese legal notice](https://www.matsuda-sangyo.co.jp/ja/policy/legalpolicy.html), repeated in the [investor disclaimer](https://www.matsuda-sangyo.co.jp/ja/ir/disclaimer.html) | 「電子的または機械的な方法を問わず、いかなる目的であれ、無断で複製または転送等を行わないよう」 (our translation: please do not copy or transfer without permission, by any electronic or mechanical method, for any purpose) |
| [English legal notice](https://www.matsuda-sangyo.co.jp/en/policy/legalpolicy.html) | "Except for private use and other uses [...] recognized by law, duplication or transfer [...] is prohibited." |

The owner ruled that this project is private use, which would fit the English page. The Japanese page allows no such exception. We took the stricter one and stopped. Neither page mentions scripts by name.

## What Quartr holds

A document list, checked without opening a document. Each quarter has a results report, and slides too.

| Quarters | Count | Counted? |
|---|---|---|
| April to December 2023 | 3 | No (2020 to 2023) |
| 2024 | 4 | Yes |
| 2025 | 4 | Yes |
| January to September 2026 | 3 | Yes |
| **Outside 2020 to 2023** | **11** | One short |

Quartr's table of financial figures starts at the same quarter. It was checked with the tax rate only, so that no revenue was seen.

## How it can be reopened

- **By waiting.** October to December 2026 would be the 12th quarter. The same quarter was dated 9 February 2024, 13 February 2025 and 13 February 2026 on Quartr, so mid-February 2027 is likely; no date was seen. Twelve is the bare minimum, all from years when, by the idea's own account, prices and revenue were rising fast. A pass would be weak evidence.
- **By permission.** Matsuda Sangyo could allow scripted private copying of its results notices (決算短信) and briefing slides. That could add 2015 to 2019, if the site still holds those years. We did not open the page that lists them.

## To settle before any figure is read

These are proposals, not a frozen design. The metal weights are still open, so no `frozen_choices.json` or scorer was written.

- **Main form:** last quarter's metals revenue x change in a basket of gold, silver, platinum and palladium prices in yen, averaged over the quarter.
- **Basket weights:** only from a split or description the company prints. If it prints none, use gold alone. The main form then equals its hardest rival, and the extra metals add nothing.
- **Palladium:** the stockpile entry says it is not in the World Bank file. The columns were not checked here.
- **Rivals:** last quarter x change in yen gold (probably the hardest); last quarter; year ago; year ago x latest growth; year ago x change in yen gold; the full-year guidance less what is already reported, for January to March.
- **Questions the reports must answer:**
  - Is a sale booked at the price of the sale month, or at a hedged or earlier price?
  - Is any metal booked net, as a fee only? Japan's revenue rule changed in April 2021. All the Quartr quarters come after it, so it matters only if older ones are added.
  - Does scrap volume rise when prices do?

## Lead: about five weeks, not proven

World Bank prices for a month appear in the first days of the next one. The company reported April to June 2026 on 7 August. That is a timetable, not dated evidence for each quarter. Two dates need care:

- **July to September 2026:** Quartr dates the report 11 November and the briefing 25 November. The report is what counts.
- **January to March:** Quartr shows dates between 13 and 27 May. Some may be the briefing, with the report out earlier.

## Seen beforehand

From the idea's entry and the task: metals revenue of JPY 177.7bn and group revenue of 208.6bn for April to June 2026, food of 30.9bn, metals of 266.2bn for April to December 2024, and guidance of 740bn for the year to March 2027. Quartr's tax rates for 13 quarters were also seen; they say nothing about revenue. Any later score should also be shown without April to June 2026.

## Sources and requests

- **Company site:** five requests: the robots file, the site map (used to find the terms), and three terms pages. No investor document was opened.
- **Quartr** (owner's standing permission): three calls, one at a time. None was refused.
- **World Bank prices and European Central Bank rates:** cleared for the project and already on disk, but not used.
- **Not tried:** the Tokyo exchange's site and republishers (not cleared).

**Rules broken:** none known. The site map was read before the terms, because it was the way to find them.

Forecasts of a reported figure, not investment advice.
