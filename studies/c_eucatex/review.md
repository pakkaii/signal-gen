# Review of the Eucatex test (26 December 2026)

**Agree: skip.** My own script gives the same score: 32.2% against 7.6%, closer in 5 of 19 and in none of the last 8. I found no data mistake that explains the loss. Totals are in [out_review.txt](out_review.txt).

## Looking for a hidden mistake

- **Customs rows are sound.** I read the raw files again: no repeated rows, no missing months for Salto or Botucatu, dollars and kilos not mixed up, and no cell of customs.csv differs.
- **Right heading.** In 2016 and 2025, fibreboard (4411) was by far the largest wood export of both towns. Adding 4410, 4412 and 4418 changes little: 32.5%, closer in 4. Paint was not added to the score; from Salto it was under 5 million dollars in 2025.
- **The plant swap is messy for one quarter.** In October to December 2018 Botucatu still shipped at the old pace, so the towns' count was far above its usual share of export revenue. The likely cause is the seller's own exports. This spoils that quarter and the same quarter of 2019. Without both: closer in 5 of 17, still skip.
- **There is a break, but late.** The towns' fibreboard dollars were about 70% of export revenue in 2017 to 2019 (without that quarter), 60 to 65% in 2022 to 2025, and about 35% in 2026. They fell by about 40 million dollars in the year to September 2026. No other town rose to match, and Sao Paulo city, where a move to the parent company might show, has almost none. The US tariff and sales from the US arm's stock may explain it; I could not prove that. The formula lost before this break as well.

## The reported line

I opened seven documents on Quartr: the accounts of Q1 2024, Q3 2024, Q1 2026, Q3 2026 and the years 2018 and 2025, and the Q3 2018 release. Figures match the local table, and the line has the same name and place. This is one document short of the eight the brief asks for.

- **The Q1 2024 misprint is real.** The export segment's net revenue on the same page is about half of the printed line, and the nine-month accounts agree with the lower figure.
- **The swap date is right.** The release says October 2018.
- The 2024 total was changed very slightly in the next year's accounts. It does not matter here.

## Could a sensible form have worked?

No. After the fact I tried windows one and three months earlier, six and twelve months of growth, a moving share, and small customs adjustments to the simple forecast. None beat 7.6%; the best only equalled it. Quarterly changes in customs value and export revenue barely move together (correlation 0.14 to 0.35).

## Wording, order and private figures

- Four corrections are marked in results.md: other wood goods, the falling share, the incomplete swap cut, and the log times.
- The first two commits are 58 seconds apart (already admitted). Quartr calls are logged in batches, so the log cannot prove the order in which pages were opened.
- One press figure was taken out of frozen_choices.json after the score (admitted). Nothing else in that file changed. The figure is still in commit f7d5060 and should go when the history is cleaned.
- No company table, quarterly figure or signed miss is in the current committed files.
- I could not check the quoted conditions of Eucatex's site, because the site is barred. I opened neither the site nor any saved copy.
- One new customs request was made (Comex Stat, three wood headings). The file stays in data/.
