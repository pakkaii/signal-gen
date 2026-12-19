# Malta International Airport: half-year revenue from its own monthly passenger notices

Tested 19 Dec 2026. Method fixed in `frozen_choices.json` before any announcement was downloaded.

## Verdict: skip

The method fixed in advance does no better than the best simple forecast. Outside 2020 to 2023 it won 8 of 16 halves against "same half a year ago × the last half's year-on-year growth", with an average miss of 3.55% against 3.68%. The bar is 70% of halves won. For caution the miss must be at least 10% smaller, and it is 3.5% smaller.

| View | Fixed form wins | Miss: form vs hardest simple |
|---|---|---|
| Outside 2020–23 (16 halves) | 8/16 | 3.55% vs 3.68% |
| H1 only | 5/8 | 3.15% vs 4.08% |
| H2 only | 3/8 | 3.94% vs 3.28% |
| Outside, before the last 8 | 5/11 | 3.32% vs 3.05% |
| Last 8 halves | 5/8 | 9.91% vs 17.36% (includes the 2022–23 recovery) |
| Last 8, not seen before freezing | 4/7 | 10.86% vs 19.05% |

- **Hardest simple forecast:** "S_growth" (same half a year ago × last half's growth). It was fixed on the 15 halves before the last 8, and outside 2020–23 it is also by far the best simple forecast; the next best misses 9.2%.
- **Against MIA's own guidance** (full-year guidance less H1, H2 only): the form won 3 of 5 halves outside 2020–23. The guidance missed by 5.7%, because MIA states it as a floor ("over €X million") and beats it every year.
- **Lead:** the forecast is ready the day after the June or December traffic notice. That is 5 to 48 days before the results, about a month on average.

**Side form (passengers only, d = 1), which cannot decide the verdict:** outside 2020–23 it won 10/16, with an average miss of 2.78% against 3.68%; 5/8 on the last 8; and 7/11 before the last 8 (3.01% vs 3.05%). That would be "caution" if it had been the method fixed in advance. The adjustment in the fixed form (last half's change in revenue per passenger) added noise: revenue per passenger does not trend smoothly from one half to the next.

## Data

- **Revenue (`halves.csv`):** half-year group revenue as first published.
  - H1 2019 onward comes from MIA's interim results notices on the Malta Stock Exchange.
  - Before 2019, MIA's exchange notices only said the interim statements had been approved, with no figures. H1 2014, 2015, 2017 and 2018 were therefore read from MIA's interim reports, using Wayback Machine copies of maltairport.com (`data/interim/`, scripts `wb_*.py`).
    - The 2014 and 2016 copies are cut off at 1 MiB. The 2014 figure was still readable from the compressed page text.
    - The 2017 report is a scan. Its fax-format page images were decoded and read by eye.
  - H1 2013 and H1 2016 are only available as the prior-year comparison printed a year later. They are flagged.
  - H2 = full-year revenue (first published) − H1.
  - FY2021–FY2025 and H1 2024 are printed rounded to €0.1m.
- **Passengers (`halfpax.csv`):** each half's passengers as known the day after the sixth month's traffic notice.
  - 12 months between 2015 and 2026 were printed only as a growth rate, an increase, a rounded figure, or inside a half-year or full-year total. Six halves (2015H1, 2016H1, 2016H2, 2018H1, 2019H1, 2026H1) use months implied from a printed growth rate and are flagged as not exact.
  - Two independent builds (`extraction/halfpax_A.csv`, `halfpax_B.csv`) agree on 29 of 32 halves. The other three differ by at most 560 passengers (0.02%).
- **Monthly passengers, revenue and guidance:** two independent extractions of all 502 MIA announcements (`extraction/A`, `extraction/B`). They agree on every figure both give.
- **Seen before freezing:** 2026H1 (results and traffic notices), plus MIA200 and MIA300.

## Checks (`checks.py`, `checks_output.txt`)

- **Passengers from build B instead of A:** no change in any count; misses change by at most 0.01 points.
- **Only exact first prints** (no comparatives, no implied passengers): too few halves are left for the full bar (4 outside 2020–23). The form won 3/4 and the side form 7/7 against "same as last half", which becomes the hardest simple forecast on that cut.
- **Per-half misses:** the fixed form and the hardest simple forecast each missed by more than 5% in 5 of the 16 halves outside 2020–23. Their big misses fall in different halves.

## Changes made after freezing, before scoring

1. Revenue for H1 2013–2018 comes from the company's archived interim reports, not the exchange notices (the notices carry no figures).
2. Half-year passengers are read from `halfpax.csv` (printed half-year and full-year totals, and implied months) instead of only summing six exact months. Without this, 2015 to 2019 could not be scored.

Neither change involved looking at scores.

## Next step

None for the fixed form. The passengers-only side form is under forward test. `forecast_live.py` saves the 2026H2 forecast once MIA's December 2026 traffic notice is out. It is scheduled to run on 20 January 2027 and is checked against the full-year results (late February 2027). A dry run on December 2025 reproduced the scored 2025H2 figures exactly (form_d1 €88.59m, form €88.53m).
