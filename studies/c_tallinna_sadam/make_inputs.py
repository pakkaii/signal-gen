"""make_inputs.py: segment note and key figures from the saved PDFs into data/seg.csv, data/kpi.csv and prints.csv. Prints checks only, no figures."""
import csv, email.utils, glob, hashlib, re, subprocess
def text(f): return subprocess.run(["pdftotext", "-table", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
NUM = r"[-–−]?\s?\d{1,3}(?:[ ,\u00a0]\d{3})*|[-–−]"
def nums(s): return [0 if x in "-–−" else float(re.sub(r"[ ,\u00a0]", "", x).replace("–", "-").replace("−", "-")) for x in re.findall(rf"(?<!\S)(?:{NUM})(?=\s{{2,}}|\s*$)", s)]
rows, bad = [], 0
for f in sorted(glob.glob("data/rep/*.pdf")):
    q = f[-10:-4]
    if q < "2018Q1": continue
    L = text(f).splitlines(); blocks = []; cur = None
    for i, l in enumerate(L):
        if re.match(r"\s*Vessel dues\s", l) and len(nums(l.split("dues", 1)[1])) == 5: cur = {"dues": nums(l.split("dues", 1)[1])}; cur["all"] = [cur["dues"]]; blocks.append(cur); continue
        if cur is None: continue
        m = re.match(r"\s*Total segment revenue\*?(?: \(note \d+\))?\s(.*)", l, re.I)
        if m:
            v = nums(" " + m[1]) or nums(L[i + 1]); cur["total"] = v; cur = None; continue
        v = nums(re.sub(r"^\s*\S.*?(?=\s{2,})", "", l))
        if len(v) == 5:
            cur["all"].append(v)
            if re.match(r"\s*Passenger fees", l): cur["pax"] = v
    ok = len(blocks) == 2 and all("total" in b and "pax" in b and len(b["total"]) == 5 for b in blocks)
    if not ok: print(q, "PARSE", len(blocks), [sorted(b) for b in blocks]); bad += 1; continue
    chk = [max(abs(sum(r[k] for r in b["all"]) - b["total"][k]) for k in range(5)) for b in blocks] + [abs(sum(b["total"][:4]) - b["total"][4]) for b in blocks]
    print(q, "lines", [len(b["all"]) for b in blocks], "largest gap of sums, EUR thousand:", chk)
    for b, col in zip(blocks, ("own", "year_ago")):
        for k in ("dues", "pax", "total"): rows.append([q, col, k, b[k][0]])
with open("data/seg.csv", "w", newline="") as h: c = csv.writer(h); c.writerow(["report", "col", "line", "ytd"]); c.writerows(rows)
LAB = {"pass": r"Number of passengers by routes", "ferry": r"Passenger vessels \(incl", "cruise": r"Cruise vessels", "crpax": r"Cruise \(traditional\)", "calls": r"Number of vessel calls", "cargo": "Cargo vessels"}
out = []
for f in sorted(glob.glob("data/kpi/*.pdf")):
    q = f[-10:-4]; b = open(f, "rb").read()
    d = [m.decode() for m in re.findall(rb"(?:CreationDate|ModDate)\s*\(D:(\d{8})", b)] + [m.decode().replace("-", "") for m in re.findall(rb"<xmp:ModifyDate>(\d{4}-\d\d-\d\d)", b)]
    d = max(d); r = {"quarter": q, "made": f"{d[:4]}-{d[4:6]}-{d[6:]}"}
    for l in text(f).splitlines():
        for k, p in LAB.items():
            if re.match(r"\s*" + p, l) and k not in r:
                v = nums(re.sub(r"^\s*\S.*?(?=\s{2,})", "", l)); r[k], r[k + "_ya"] = v[0], v[1]
    if q[:4] in "2018 2019 2023 2024 2025 2026" or q[:4] == "2022": print(q, r["made"], "calls add up:", r["ferry"] + r["cruise"] + r["cargo"] - r["calls"], r["ferry_ya"] + r["cruise_ya"] + r["cargo_ya"] - r["calls_ya"])
    out.append(r)
with open("data/kpi.csv", "w", newline="") as h: c = csv.DictWriter(h, ["quarter", "made"] + [k + s for k in LAB for s in ("", "_ya")]); c.writeheader(); c.writerows(out)
P = {r["quarter"]: (email.utils.parsedate_to_datetime(r["exchange_file_stamp_utc"]).date().isoformat(), "exchange") for r in csv.DictReader(open("stamps.csv"))}
for r in csv.DictReader(open("requests_log.csv", encoding="utf-8")):      # reports of 2022: company file stamp, only used long afterwards
    m = re.match(r"data/rep/(2022Q\d)", r["saved_as"])
    if m: P.setdefault(m[1], (email.utils.parsedate_to_datetime(r["last_modified"]).date().isoformat(), "company site"))
with open("prints.csv", "w", newline="") as h: c = csv.writer(h); c.writerow(["quarter", "printed", "stamp_from"]); c.writerows([k, *v] for k, v in sorted(P.items()))
with open("inputs_sha256.txt", "w") as h:
    for f in ("data/seg.csv", "data/kpi.csv"): h.write(hashlib.sha256(open(f, "rb").read()).hexdigest() + "  " + f + "\n")
print("not parsed:", bad)
