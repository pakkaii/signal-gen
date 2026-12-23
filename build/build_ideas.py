"""Builds ideas.csv from the IDEAS list and checks every source name against the source CSV.

Run:  python build/build_ideas.py "open-signal-sources.csv"
"""
import csv
import sys
from pathlib import Path

from ideas_data import IDEAS as I1
from ideas_data2 import IDEAS2
from ideas_data3 import IDEAS3
from ideas_data4 import IDEAS4
from ideas_data5 import IDEAS5
from ideas_data6 import IDEAS6

try:
    from ideas_data7 import IDEAS7
except ImportError:
    IDEAS7 = []

BATCH1 = I1 + IDEAS2 + IDEAS3 + IDEAS4 + IDEAS5 + IDEAS6
for _r in BATCH1:
    _r["batch"] = 1
for _r in IDEAS7:
    _r["batch"] = 2
BATCH3 = []
for _g in "abcdefg":
    try:
        BATCH3 += getattr(__import__("ideas_data8" + _g), "IDEAS8" + _g.upper())
    except ImportError:
        pass
for _r in BATCH3:
    _r["batch"] = 3
BATCH4 = []
for _g in "hijklmn":
    try:
        BATCH4 += getattr(__import__("ideas_data9" + _g), "IDEAS9" + _g.upper())
    except ImportError:
        pass
for _r in BATCH4:
    _r["batch"] = 4
from test_results import TEST_RESULT, OVERRIDES, NEW_ROWS, REVIEWED
for _r in NEW_ROWS:
    _r["batch"] = 5
IDEAS = BATCH1 + IDEAS7 + BATCH3 + BATCH4 + NEW_ROWS
_names = {r["company"] for r in IDEAS}
for _c, _ch in OVERRIDES.items():
    assert _c in _names, _c
    next(r for r in IDEAS if r["company"] == _c).update(_ch)
for _c in REVIEWED:
    assert _c in _names, "review for unknown company: " + _c
for _c in TEST_RESULT:
    assert _c in _names, "test result for unknown company: " + _c
for _r in IDEAS:
    _r["test result"] = TEST_RESULT.get(_r["company"], "Not tested")
    if _r["company"] in REVIEWED:  # independent review of earlier passes replaces the earlier text
        _r["test result"] = REVIEWED[_r["company"]]

EXPOSURE = {5: "Strong", 4: "Strong", 3: "Medium", 2: "Weak", 1: "Weak"}
LEAD = {5: "Long", 4: "Long", 3: "Useful", 2: "Short", 1: "Little or none: the company reports first or within days"}

COLUMNS = [
    "rank", "industry", "company", "ticker and exchange", "reported figure forecast",
    "the signal in one sentence", "sources used", "how the signal maps to the figure",
    "company's own earliest disclosure", "days of lead", "share of company covered",
    "history available", "quarters testable", "update frequency", "cost", "skill",
    "main pitfall", "terms concern",
    "score: lead", "score: share", "score: quarters testable", "score: access", "score: ease",
    "test penalty", "total", "exposure flag", "lead flag", "test verdict", "test result", "batch",
    "verification links",
]
SCORES = ["score: lead", "score: share", "score: quarters testable", "score: access", "score: ease"]

# A failed test on real data demotes the idea: total = five scores + test penalty.
# The verdict is read from the start of the test result line (after "Market study N (...): ").
VERDICTS = [  # (start of the line, verdict, penalty); checked in this order
    ("worth building with caution", "Caution", -1),
    ("worth building", "Passed", 0),
    ("build with caution", "Caution", -1),
    ("promising but too few quarters", "Too few quarters", 0),
    ("too few quarters", "Too few quarters", 0),
    ("not testable", "Not testable", 0),
    ("no lead", "Failed: no lead", -4),
    ("skip", "Failed", -4),
]


def test_verdict(result):
    if result == "Not tested":
        return "Not tested", 0
    text = result.split("): ", 1)[1].lower()
    for start, verdict, penalty in VERDICTS:
        if text.startswith(start):
            return verdict, penalty
    raise ValueError("test result with no recognised verdict: " + result)
ALLOWED_COST = {"Free", "Free account", "Freemium"}


def main(source_csv: str) -> None:
    with open(source_csv, encoding="utf-8-sig", newline="") as f:
        sources = {r["Name"]: r for r in csv.DictReader(f)}

    problems = []
    rows = []
    for idea in IDEAS:
        row = dict(idea)
        names = [s.strip() for s in row["sources used"].split(";")]
        for n in names:
            if n not in sources:
                problems.append(f"{row['company']}: source not in CSV: {n!r}")
            elif sources[n]["Cost"] not in ALLOWED_COST:
                problems.append(f"{row['company']}: source is paid: {n!r}")
        # cost and skill are taken from the CSV, not typed by hand
        row["cost"] = "; ".join(f"{n}: {sources[n]['Cost']}" for n in names if n in sources)
        row["skill"] = "; ".join(f"{n}: {sources[n]['Skill']}" for n in names if n in sources)
        for s in SCORES:
            if row[s] not in (1, 2, 3, 4, 5):
                problems.append(f"{row['company']}: bad {s}")
        row["test verdict"], row["test penalty"] = test_verdict(row["test result"])
        row["total"] = sum(row[s] for s in SCORES) + row["test penalty"]
        row["exposure flag"] = EXPOSURE[row["score: share"]]
        row["lead flag"] = LEAD[row["score: lead"]]
        if "http" not in row["verification links"] and "unverified" not in row["verification links"]:
            problems.append(f"{row['company']}: no link and not marked unverified")
        rows.append(row)

    rows.sort(key=lambda r: (-r["total"], -r["score: share"], r["company"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i

    out = Path(__file__).resolve().parent.parent / "ideas.csv"
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)

    print(f"wrote {len(rows)} rows to {out}")
    for r in rows:
        print(f"{r['rank']:>3}  {r['total']:>2}  {r['company']}")
    # ---- step 4 checks ----
    from collections import Counter
    cats = Counter()
    cross = 0
    used = set()
    for r in rows:
        names = [s.strip() for s in r["sources used"].split(";")]
        used.update(names)
        cs = {sources[n]["Category"] for n in names if n in sources}
        cross += len(cs) > 1
        for c in cs:
            cats[c] += 1
    allcats = {v["Category"] for v in sources.values()}
    print("rows:", len(rows))
    print("industries:", len({r["industry"] for r in rows}))
    _cc = Counter(r["company"].split(" (")[0] for r in rows)
    print("max ideas per company:", max(_cc.values()), [c for c, v in _cc.items() if v > 1])
    print("exposure flags:", dict(Counter(r["exposure flag"] for r in rows)))
    print("lead flags:", dict(Counter(r["lead flag"].split(":")[0] for r in rows)))
    print("by batch:", dict(Counter(r["batch"] for r in rows)))
    print("tested rows:", sum(r["test result"] != "Not tested" for r in rows))
    print("distinct sources used:", len(used))
    print("ideas combining 2+ categories:", cross)
    print("rows with a link:", sum("http" in r["verification links"] for r in rows))
    print("rows containing 'unverified':", sum("unverified" in " ".join(str(v) for v in r.values()) for r in rows))
    for c in sorted(allcats):
        print(f"  {cats[c]:>3}  {c}" + ("   <-- BELOW 3" if cats[c] < 3 else ""))
    print("PROBLEMS:" if problems else "no problems")
    for p in problems:
        print("  ", p)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / "open-signal-sources.csv"))
