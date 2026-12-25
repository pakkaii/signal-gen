# Independent review of the passed ideas (22 November 2026)

> **Later correction, 25 December 2026:** four of the six passes below that stood, or were thought to stand, are now "too few quarters": Airbus, Outback, Fastned and B&M. See the [source check](SOURCE_CHECK_2026-12-25.md).

Every idea recorded as "worth building" was handed to independent reviewers whose job was to break the result. Each study had three reviewers with different tasks (the store-count study had four):

1. **Future data:** trace exactly which inputs each forecast used and when each became public; look for any choice made with knowledge of the outcome.
2. **Source figures:** check the company figures and release dates against the source documents and recompute the headline numbers.
3. **Verdict:** judge the evidence against the project's current rules in `DEEP_TEST_PROTOCOL.md`.

Boeing, Rio Tinto and Cheniere were reviewed first (9 reviewers), then the 16 earlier passes (22 reviewers). Reviewers could not change any file. Their findings were weighed and the verdicts below recorded; the reviewed text for each idea is in `build/test_results.py` (`REVIEWED`).

## Outcome

Of 17 passes, **6 stand** and **11 were downgraded**.

| Idea | Before | After | Deciding reason |
|---|---|---|---|
| Boeing | Passed | **Passed** | Three reviewers could not break it; price weights checked; survives 20 to 30% errors in them |
| Airbus | Passed | **Passed** | Holds against the harder simple forecast (22 of 25; 6 of the last 8); inputs public 19 to 42 days ahead |
| SK hynix | Passed | **Passed** | Holds against the hardest simple forecast found (33 of 38; 8 of the last 8) and with two months of data |
| Outback (Bloomin' Brands) | Passed | **Passed** | 13 of 14 against "same quarter a year ago"; no quarters filtered out |
| Fastned | Passed | **Passed** | 11 of 13 against a four-quarter average; no quarters filtered out |
| B&M | Passed | **Passed** | 10 of 13 against both harder simple forecasts; unchanged with no filter |
| Volkswagen | Passed | Too few quarters | 11 quarters outside 2020 to 2023, the rule needs 12; the last eight were scored twice |
| Sands China | Passed | Caution | Never tested against "same revenue as last quarter": 18 of 31, and 4 of the last 8 |
| Okuma | Passed | Caution | Never tested against "same as last quarter": 24 of 36 (67%); version chosen on the quarters it was scored on |
| CEZ | Passed | Caution (nuclear: no lead) | CEZ's own plant bulletins give nuclear output every working day |
| Ross Stores | Passed | Caution | Ross announces each batch of openings by press release before the quarter ends |
| McDonald's Japan | Passed | Caution | The company publishes its count monthly; the lead is about a week, not 40 days |
| Dollarama | Passed | Caution | 5 of 11 against "same quarter a year ago"; broken-scraper quarters removed with hindsight |
| Accor | Passed | Caution | Larger miss than a four-quarter average of reported openings |
| Sweetgreen | Passed | Caution | Latest quarter removed with hindsight; scraper covered 82% and then changed scope |
| Shake Shack | Passed | Caution | Two failed quarters removed with hindsight; scraper broken since October 2026 |
| Burlington | Passed | Too few quarters | 10 quarters; the latest, where the scraper broke, was removed with hindsight |

No reviewer found a forecast that used data from its own future. The downgrades came from three faults in how the earlier tests were set up.

## The three faults

1. **The simple forecast was too easy.** The store-count test compared only with "same openings as last quarter"; the Sands China and Okuma tests left out "same as last quarter". Against the harder simple forecast, several results kept a smaller average miss but lost the win rate the rule requires.
2. **The store-count filter used hindsight.** A quarter was tested only if the scraped count was "in step" with the reported count, and that check used the reported figure of the very quarter being forecast. So a quarter was dropped exactly when the scraper turned out wrong. Five of the ten chains were affected; the three that still pass had no quarters dropped.
3. **The company's own earlier disclosure was missed.** Ross announces openings by press release, McDonald's Japan publishes its count monthly, and CEZ's plants post output daily. In each case the company gives the figure, or most of it, before or as the signal completes.

## What this means for the other store-count results

The same filter and the same single simple forecast were used for all 58 chains, including those recorded as "caution" or "failed". Their verdicts were not re-reviewed. They can only be weaker than recorded, not stronger, so no failed chain would pass on review.

## What changed in the method

- The harder simple forecast now always includes "same as last period" for a level, and "same period a year ago" for anything seasonal.
- A filter that decides which periods are tested may use only what was known before the period's figure was reported.
- A scraped source is checked for breaks at the latest date before any result is recorded.
- A result recorded as "worth building" is reviewed independently first.

## Cost

31 reviews, about 4.5 million tokens, about 25 minutes of wall-clock time.
