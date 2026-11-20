"""Rebuilds pathways_rest.md, pathways_batch3.md and pathways_batch4.md from the drafts in
build/writeups, putting the current ideas.csv rank in front of each heading and checking each
section against its row. Run from the project folder after build_ideas.py:

    python -I build/merge_writeups.py
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "build")
ROOT = Path(".")
W = ROOT / "build" / "writeups"
NEED = ["**Data to collect.**", "**Build steps.**", "**First one-day test.**",
        "**What would prove it wrong.**", "**Simple forecast to beat.**"]
EXP = {5: "Strong", 4: "Strong", 3: "Medium", 2: "Weak", 1: "Weak"}
LEAD = {5: "Long", 4: "Long", 3: "Useful", 2: "Short", 1: "Little or none"}

ideas = list(csv.DictReader(open(ROOT / "ideas.csv", encoding="utf-8-sig")))
rank = {r["company"]: int(r["rank"]) for r in ideas}
src = {r["company"]: r["sources used"] for r in ideas}
issues = []


def sections(path):
    t = "\n" + open(path, encoding="utf-8").read()
    return [s.strip().rstrip("-").strip() for s in re.split(r"\n(?=## )", t) if s.strip().startswith("## ")]


def check(company, row, s, with_flags=True):
    lines = s.split("\n")
    for n in NEED:
        if s.count(n) != 1:
            issues.append(f"{company}: label {n} x{s.count(n)}")
    w = len(s.split())
    if not 95 <= w <= 215:
        issues.append(f"{company}: {w} words")
    if "—" in "\n".join(lines[1:]):
        issues.append(f"{company}: em dash in body")
    if with_flags:
        e, l = EXP[row["score: share"]], LEAD[row["score: lead"]]
        if f"Exposure: {e}" not in lines[1] or f"Lead: {l}" not in lines[1]:
            issues.append(f"{company}: flag line mismatch: {lines[1]} (row says {e} / {l})")


def numbered(company, s, add_sources):
    lines = s.split("\n")
    lines[0] = lines[0].replace("## ", f"## {rank[company]}. ", 1)
    if add_sources:
        lines.insert(2, f"*Sources: {src[company]}.*")
    return rank[company], "\n".join(lines)


def head_of(path):
    return open(path, encoding="utf-8").read().split("\n---\n", 1)[0].rstrip() + "\n"


def write(path, head, secs):
    body = "\n\n---\n\n".join(s for _, s in secs)
    open(path, "w", encoding="utf-8").write(head + "\n---\n\n" + body + "\n")
    print(path, len(secs), "sections")


# ---- pathways_rest.md (batches 1 and 2, drafted from the CSV rows) ----
out = []
for i in range(1, 5):
    rows = json.load(open(W / f"part{i}.json", encoding="utf-8"))
    for r, s in zip(rows, sections(W / f"part{i}.md")):
        out.append(numbered(r["company"], s, False))
write(ROOT / "pathways_rest.md", head_of(ROOT / "pathways_rest.md"), sorted(out))

# ---- pathways_batch3.md ----
out = []
for g in "abcdefg":
    mod = getattr(__import__("ideas_data8" + g), "IDEAS8" + g.upper())
    secs = sections(W / f"b3_{g}.md")
    if len(secs) != len(mod):
        issues.append(f"b3_{g}: {len(secs)} sections vs {len(mod)} rows")
    for r, s in zip(mod, secs):
        check(r["company"], r, s)
        out.append(numbered(r["company"], s, True))
write(ROOT / "pathways_batch3.md", head_of(ROOT / "pathways_batch3.md"), sorted(out))

# ---- pathways_batch4.md, grouped by the idea it came from ----
THEMES = [
    ("Cruise tracking", "h", ["Carnival", "Viking"]),
    ("Baltic and North Sea shipping", "h", ["Neste", "Orlen", "HHLA", "UPM"]),
    ("European gas storage", "h", ["Var Energi", "Yara", "Centrica"]),
    ("Rig count", "h", ["Halliburton", "Liberty", "Patterson"]),
    ("Pests and diseases", "i", ["Dole", "Deoleo", "FMC", "UPL"]),
    ("Crop conditions", "i", ["SLC", "Adecoagro", "Andersons", "Bunge"]),
    ("Store openings and closures", "j", ["Chagee", "Mixue", "H&M", "Macy", "Starbucks", "Advance Auto", "Five Below"]),
    ("Store spacing and cannibalisation", "j", ["Dutch Bros", "Zabka", "Casey"]),
    ("Flight data", "k", ["Wizz", "Lufthansa", "Flughafen Wien", "Athens", "JetBlue"]),
    ("Electric-vehicle registrations", "k", ["BMW", "Leapmotor", "Fastned", "Kempower"]),
    ("Shipment records", "l", ["YETI", "SharkNinja", "Mattel", "Lovesac", "Floor", "Vita Coco"]),
    ("Distributor chip stock", "l", ["Microchip", "Avnet"]),
    ("Rail traffic", "l", ["Union Pacific", "CSX", "Core Natural", "Greenbrier", "Knight-Swift"]),
    ("German truck mileage", "m", ["DHL", "KION", "thyssenkrupp"]),
    ("European plant emissions", "m", ["Salzgitter", "voestalpine", "Heidelberg"]),
    ("Machine working hours", "m", ["Hitachi", "Sany", "United Rentals", "Epiroc", "Kubota"]),
    ("Office attendance", "n", ["Compass", "Aramark", "Sodexo", "SL Green"]),
    ("Job postings", "n", ["ZipRecruiter", "SEEK", "Hays", "AMN", "Randstad"]),
]
by_group = {}
for g in "hijklmn":
    try:
        mod = getattr(__import__("ideas_data9" + g), "IDEAS9" + g.upper())
    except ImportError:
        continue
    secs = sections(W / f"b4_{g}.md")
    if len(secs) != len(mod):
        issues.append(f"b4_{g}: {len(secs)} sections vs {len(mod)} rows")
    for r, s in zip(mod, secs):
        check(r["company"], r, s)
        by_group.setdefault(g, []).append((r["company"], numbered(r["company"], s, True)))
if by_group:
    used = set()
    parts = []
    for title, g, keys in THEMES:
        chunk = []
        for k in keys:
            hit = [(c, ns) for c, ns in by_group.get(g, []) if c.lower().startswith(k.lower()) or k.lower() in c.lower()]
            if not hit:
                issues.append(f"theme '{title}': no section for {k}")
                continue
            c, ns = hit[0]
            used.add(c)
            chunk.append(ns)
        parts.append(f"# {title}\n\n" + "\n\n---\n\n".join(s for _, s in sorted(chunk)))
    left = [c for g in by_group for c, _ in by_group[g] if c not in used]
    if left:
        issues.append(f"batch 4 sections not placed in a theme: {left}")
    p4 = ROOT / "pathways_batch4.md"
    head = head_of(p4) if p4.exists() else "# Build pathways, batch 4\n"
    open(p4, "w", encoding="utf-8").write(head + "\n---\n\n" + "\n\n---\n\n".join(parts) + "\n")
    print(p4, sum(len(v) for v in by_group.values()), "sections")

print("ISSUES:" if issues else "no issues")
for i in issues:
    print("  ", i)
