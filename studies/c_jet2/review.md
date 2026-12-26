# Independent review: Jet2, October to March passengers (26 December 2026)

**I agree: build with caution.** The sums are right and no rival I could build changes the word. But it is a thin caution: exactly 12 half-years, close to bookkeeping, and the project had seen the full-year number for 5 of the last 8.

| | Won | Our miss | Hardest rival's miss |
|---|---|---|---|
| Frozen score | 8 of 12 | 5.45% | 8.38% |
| Last 8 | 6 | 2.02% | 7.47% |
| Second set of company figures | 9 of 12 | 4.36% | 8.28% |

Numbers come from `review.py` (own code, does not use `score.py` or `build_signal.py`) and are in `out_review.txt`. No reported figure is printed there.

## 1. Twelve, or too few?

**Twelve stands.** I looked for a reason to drop one, since a single one would mean "too few".

- **March 2009 and March 2019 are rightly out.** Files they need carry run dates after the results. The frozen rule says such a half is not scored. An earlier print may have existed, but nobody can show it.
- **Leaving out 2019 helped us, and the draft did not say so.** It would have been a loss (9% against 4%). The change was committed 21 seconds after the regulator's sums, which held that half. The rule is mechanical and was fixed earlier, so I accept it. With 2019 it is 8 of 13; with 2009, 9 of 13; with both, 9 of 14. Caution each time.
- **Thin leads (2010, 2011, 2012, 2014) do not remove a half.** A run date is not proof of publication, and 6 or 7 days is thin. But the rules named a fallback: growth from October to February. Its files ran at least 16 days before the results in every counted half. If we allow 7, 10 or 14 days for publication instead of 5, all 12 stay, with 9 wins and 5.0% to 5.1%. With 21 days one half goes: too few.
- **Charter passengers (2010, 2011).** The frozen rule keeps such halves and marks them. The annual reports for [2010](https://web.quartr.com/m/sources/s44186974673) and [2011](https://web.quartr.com/m/sources/s54782719251) also print one even row for both years, so a like-for-like figure exists. Using it gives 9 of 12.
- **Rounding to 0.1 million** can move an early winter by up to 11%. It is noise, and it does not flatter us: without 2010 to 2013 we win 6 of 8 with 2.0% against 7.5%.

## 2. Halves partly seen

| Who | What was seen | Of the last 8 |
|---|---|---|
| The idea's checker | full years to March 2016, 2017, 2018, 2025, 2026 | **5** |
| The checker | also one first half (September 2014) | 6 |
| The checker | also the first half to September 2025, so all of the half to March 2026 | |
| This tester | the year to March 2026 and the September 2014 half | 2 |

- Nobody had set them beside the regulator's count, and nothing in the formula is fitted.
- **On the 7 unseen halves:** 4 won. We miss by 7.7% against 9.2% for the named rival, but the best rival on those 7 alone misses by 6.4%. With the second set of figures, 6 of 7 against the named rival.
- **The project's cap** (Genmab, Agenus, Bermaz Auto) stops at caution, where this already is.
- **Would harder rules give skip? No, "too few".** Genmab's own rule also asked for 70% wins on the unseen periods. We have 57%, so under that rule caution would go. But it was written for Genmab, and dropping seen periods leaves 7, too few for any other word. I do not apply it. The reader must be told, and now is.

## 3. Rivals

- **Everything used was in print.** Winter seat growth comes from the November report or the February update, first-half growth from the November report. I searched all 73 saved notices for winter seats, passenger outlook and load factor.
- **No trading update gave the full-year number or load factor early** for any counted half. Only April 2020 did, and it is not counted. The June 2012 outlook ("approximately 10%") and the February 2024 bookings are already rivals. Quartr's reports show no winter seat number for 2015 to 2018.
- **Averages of three, four and six halves** were asked for by the round's brief and not named. They are weak: 23% to 27%.
- **Joins of two or three forecasts:** 820 pairs and 10,660 triples of the 32 named rivals and 9 I added. The smallest miss is 8.0% (7.4% on the second set). We never win fewer than 7 of 12. The word is never skip. This is unlike China Suntien, where a plain join decided.

## 4. Rebuild and sources

- **Regulator:** 237 months read again from the files. Every sum and run date matches.
- **Company:** my script found 36 of the 38 figures in the saved notices. The other two I checked by hand: the year to March 2009 is in the [annual report](https://web.quartr.com/m/sources/s83152420497), and the first half of September 2014 is the sum of two printed parts. All 19 results dates match.
- **Restatements:** the early finer figures are in the second set. In the year-ago figures I read (2013 to 2018 and 2023 to 2026), nothing else moved by more than rounding.

## 5. Weak points

- **The count alone misses by 4.1%, less than our formula.** The draft said this, but low down. Now it is near the top. "A live forecast could simply use the count" was too quick: in 2024 to 2026 the formula misses by 0.4%, the count by 1.7%, always too high.
- **2018 and 2019 are linked.** The count was 9% under Jet2's figure in 2018 and normal again in 2019. A formula based on the year before pays twice for such a year.
- **One half removed:** 7 or 8 wins of 11, our miss at most 78% of the rival's. One win flipped: still caution.
- **Halves drawn again at random:** at least caution in 84% of draws, skip in 16%.

## 6. Permission, and what git gives away

- **Investegate:** permission is reported by the owner, 26 December 2026, for Jet2's and Wizz Air's old notices only. `results.md` says so, and that nobody here has seen it. Its extent (publishing figures?) is not recorded.
- **CAA:** no licence, no terms and no ban found. The draft says so. "Our own sums" are half-year totals of a public table, not a new figure.

Nothing was removed and history was not rewritten. All of it is in commits not yet pushed. To drop or blank before any push: **Later:** all of it was taken out on 27 December 2026, before publishing.

| File | Commits | What it gives away | Advice |
|---|---|---|---|
| `company.csv`, `company_alt.csv` | 3042afc | Jet2's passengers for 19 years | drop |
| `outlook.csv` | 3042afc | seat plans | drop |
| `notices.csv` | 7d21c2c | Investegate's list of 852 notices | drop |
| `signal.csv` | 0866050, b5be74b | the regulator's totals, 5 windows a year | drop, or keep if the owner accepts "no terms found" |
| `out_first.txt`, `out_alt.txt` | 2f75606, 9be794f | reported figures, forecasts, growth, signed misses | blank lines 2 to 15 in each |
| `out_checks.txt` | 9be794f | misses by half; with the public count they rebuild much of the figures | blank lines 2 to 6 and 10 to 14 |
| `results.md` | c7ce33b and later | table "Half by half" | blank the figures, or keep if the permission covers it |
| `frozen_choices.json`, `frozen_amendment.json` | 7d21c2c; 3042afc, 0866050, b5be74b | a few typed figures | minor; the owner's call |
| `requests_log.csv` | five commits | links only | keep |

## Corrected in results.md (marked there)

Halves seen beforehand; the count alone moved up; 2019 a loss and when it was dropped; 2009; charter shown only for 2011; size of the rounding; which form to use live.

**What would lift it:** new half-years. March 2027 is the next. If the February 2027 statement prints October to December passengers, the rival must know them.

Four Quartr documents and one search were opened. No web requests.

Forecasts of a reported figure, not investment advice.
