# Brief for batch 3 writers

Today is 20 November 2026. Project folder: the repository root.

## Goal

The project is a list of ideas for forecasting a listed company's reported figure from free public data sources. You are given a spec file with 10 to 14 ideas (group letter X, file `build/writeups/spec_X.json`). For each idea you will (1) check the company facts on the web, (2) write one row of structured data, and (3) write one build pathway.

The house rule: an idea is NOT rejected for weak exposure or for having no lead. Those are stated honestly and scored low. Drop an idea only if the company is not listed on a stock exchange today; say so in your final report instead of writing a row.

## Read first

1. `build/ideas_data.py` lines 1 to 20: the scoring scale (five scores, 1 to 5).
2. `build/ideas_data7b.py`: example rows in the exact format you must produce.
3. `pathways_batch2.md`: example pathway sections in the exact format you must produce.
4. Your spec file `build/writeups/spec_X.json`.
5. For each source named in your spec, read its row in the source list `open-signal-sources.csv` (columns: What is there, Use it for, Watch out for, Terms, Update frequency, History). Filter by Name with a short Python command run as `python -I -c "..."`; do not read the whole file.

## Step 1: check each company on the web

Prefer the company's investor-relations page, an exchange filing or a press-release wire. Confirm:
- ticker and exchange, and that it is listed today;
- that it reports the figure named in the spec, and how often;
- the EARLIEST place the company itself publishes that figure (monthly update, trading statement or earnings release) and how many days after the period ends, with one real recent date;
- the share of the company the signal speaks to, if you can find it.

Never guess. If you cannot confirm something, write the word "unverified" next to it in the row.

## Step 2: write rows to `build/ideas_data8X.py`

The file must look like this, one `R(...)` call per idea, in spec order:

```python
"""Batch 3, group X."""
from ideas_data2 import R

IDEAS8X = [
    R("industry", "Company", "TICKER, Exchange",
      "reported figure forecast (with one recent real value if found)",
      "the signal in one sentence",
      "Source Name One; Source Name Two",
      "how the signal maps to the figure",
      "company's own earliest disclosure, with lag in days and a real date",
      "days of lead",
      "share of company covered, as a band and a reason",
      "history available",
      "quarters testable",
      "update frequency",
      "main pitfall",
      "terms concern",
      (lead, share, quarters, access, ease),
      "https://link1 ; https://link2"),
]
```

Rules for rows:
- The sources string must use the exact Names from your spec, separated by "; ". You may drop a source that turns out to be useless, but do not add sources that are not in your spec.
- Scores follow the scale in `build/ideas_data.py`. Lead counts from the day the full-period signal is complete to the company's first disclosure; if the company reports first, lead is 1. For share, mark down one or two points when the signal measures a whole market, not the company. Be strict: these ideas were once rejected, so most should score low on lead or share.
- "terms concern" must reflect the source's Terms and Watch out for columns. If a source forbids automated collection, say it must be read by hand.
- Plain language for a reader new to these industries; define any industry term in a few words. No em dashes inside rows.
- At least one real URL in the links field.
- Python strings must be valid: use double quotes and avoid double-quote characters inside the text.

## Step 3: write pathways to `build/writeups/b3_X.md`

One section per idea, in the same order, in exactly the shape used in `pathways_batch2.md`:

```
## Company short name (TICKER) — figure in a few words
*Exposure: Strong|Medium|Weak. Lead: Long|Useful|Short|Little or none (days).*

**Data to collect.** ...

**Build steps.**
1. ...

**First one-day test.** ...

**What would prove it wrong.** ...

**Simple forecast to beat.** ...

---
```

- Exposure is Strong for a share score of 4 or 5, Medium for 3, Weak for 1 or 2. Lead is Long for a lead score of 4 or 5, Useful for 3, Short for 2, "Little or none" for 1.
- 100 to 190 words per section. Three to six build steps. The em dash appears only in the heading line.
- Company facts and numbers in a section must also be in that idea's row.
- If lead is "Little or none", say the use is a running check or an after-the-fact explanation, not a forecast.
- Respect terms: "copy by hand" or "start a log now" where needed; never tell the reader to scrape a source that forbids it.

## Step 4: self-check before finishing

Run this from the project folder and fix anything it reports (replace X with your letter, lower case in the file name and upper case in the list name):

```
python -I -c "import sys,csv; sys.path.insert(0,'build'); m=__import__('ideas_data8X'); rows=getattr(m,'IDEAS8X'); n={r['Name']:r for r in csv.DictReader(open(r'open-signal-sources.csv',encoding='utf-8-sig'))}; [print('BAD SOURCE',r['company'],s) for r in rows for s in [x.strip() for x in r['sources used'].split(';')] if s not in n or n[s]['Cost']=='Paid']; [print('BAD SCORE',r['company']) for r in rows if any(r[k] not in (1,2,3,4,5) for k in r if k.startswith('score'))]; [print('NO LINK',r['company']) for r in rows if 'http' not in r['verification links']]; print(len(rows),'rows ok')"
```

Do not create or edit any other file. Do not run `build_ideas.py`.

## Final report (keep it short)

- Number of rows and sections written.
- Any idea you did not write, and why.
- Any surprising fact that changes an idea (delisting, merger, the company stopped reporting the figure).
