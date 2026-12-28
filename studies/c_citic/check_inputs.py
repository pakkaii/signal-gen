"""Checks of the inputs before any score, and their fingerprints (inputs_sha256.csv). No reported figure is set beside turnover."""
import csv
import hashlib
import json
import re

from get_turnover import QUARTERS, open_days, path
from net import DATA, HERE

# read by eye from the saved pages: Shanghai and Shenzhen A-share turnover, million yuan
EYE = {k: tuple(v) for k, v in json.load(open(DATA / "eye_days.json")).items()}  # 14 days, kept local
KNOWN = {2012: 243, 2013: 238, 2014: 245, 2015: 244, 2016: 244, 2017: 244, 2018: 243, 2019: 244, 2024: 242, 2025: 243}


def main():
    D = {r["date"]: r for r in csv.DictReader(open(DATA / "turnover_days.csv"))}
    Q = {r["quarter"]: r for r in csv.DictReader(open(HERE / "turnover_quarters.csv"))}
    bad = [d for d, (a, b) in EYE.items() if (float(D[d]["sh_a"]), float(D[d]["sz_a"])) != (a, b)]
    print(f"days read by eye {len(EYE)}, wrong: {bad}")
    for y, n in KNOWN.items():
        k = sum(int(r["open_days"]) for q, r in Q.items() if q[:4] == str(y))
        print(y, "trading days", k, "known", n, "ok" if k == n else "DIFFERENT")
    # second, separate reading of every page: plain search in the text, summed again
    S = {q: [0, 0] for q in QUARTERS}
    stale = []
    for q in QUARTERS:
        for d in open_days(q):
            t = path(d).read_text(encoding="utf-8")
            if t.count(f"{d:%d/%m/%Y}") < 3:
                stale.append(str(d))
            row = next(r for r in json.loads(t)["data"] if "Total turnover <br>(Mil. dollars)" in json.dumps(r))
            v = [float(x.replace(",", "")) for x in re.findall(r"RMB ([\d,]+)", json.dumps(row))]
            S[q][0] += v[0]
            S[q][1] += v[2]
    off = [q for q in QUARTERS if abs(S[q][0] - float(Q[q]["sh_a_sum"])) > 1 or abs(S[q][1] - float(Q[q]["sz_a_sum"])) > 1]
    print("quarters whose second sum differs:", off, "| days on which Hong Kong itself was shut (its own date is another day; Shanghai and Shenzhen are checked in make_turnover.py):", stale)
    order = sorted(D)
    jump = [(b, round(sum(float(D[b][k]) for k in ("sh_a", "sz_a")) / sum(float(D[a][k]) for k in ("sh_a", "sz_a")), 2))
            for a, b in zip(order, order[1:])]
    print("largest day-to-day jumps:", sorted(jump, key=lambda x: -abs(x[1] - 1))[:8], "smallest:", sorted(jump, key=lambda x: x[1])[:4])
    sha = lambda b: hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()
    rows = [(n, sha((HERE / n).read_bytes())) for n in ("frozen_choices.json", "score.py", "trading_days.py", "make_inputs.py",
            "make_turnover.py", "prints.csv", "notices.csv", "reports_quartr.csv", "documents.csv", "turnover_quarters.csv")]
    rows.append(("data/turnover_days.csv (not published)", sha((DATA / "turnover_days.csv").read_bytes())))
    h = hashlib.sha256()
    for q in QUARTERS:
        for d in open_days(q):
            h.update(path(d).read_bytes())
    rows.append((f"all {len(D)} day pages in order (not published)", h.hexdigest()))
    with open(HERE / "inputs_sha256.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "sha256"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
