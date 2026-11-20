# Brief: collect reported store counts

Today is 20 November 2026. Project folder: the repository root.

We have a weekly count of each chain's locations from its own store finder (All The Places, 2022 to 2026). To test it, we need what each company itself reported. Your job is to collect the company's reported store count at the end of every reporting period from 2022 onward, from its own releases or filings, by web search.

## For each company in your list

- One value per reporting period (quarter, or half-year if that is all it reports), from Q1 2022 (or the first period after listing) to the latest available, with the period end date.
- Use the count whose scope best matches the scope note given, and say which count you used (for example "system-wide shops", "company-operated plus franchised, US only", "stores in Poland").
- The release date of that figure (when the company first published it).
- One source URL per value (a release, a filing, or a results presentation; a wire copy is fine). Several values may share one URL if a table gives a history.
- If a value cannot be found, leave the row out rather than guessing. Never estimate.

## Output

Write `studies/store_counts/data/reported_<your letter>.csv` (create it; write nothing else) with exactly these columns:

```
company,period_end,reported_count,release_date,scope_used,source_url
```

- `company` must be the exact name given in your list.
- Dates as YYYY-MM-DD. If you only know the release month, use the 15th and add "(day unverified)" to scope_used.
- Use Python's csv module to write the file so commas inside fields are quoted.

## Final report (short)

- Companies done and number of values for each.
- Any company where the reported scope clearly differs from the store-finder scope note.
- Anything that blocked you.
