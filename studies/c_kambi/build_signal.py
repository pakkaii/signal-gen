"""Match files -> one row per quarter. Uses match results only; never reads margins."""
import collections, csv, datetime as dt, json, math, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
LG = ["en", "es", "de", "it", "fr"]
SEASONS = ["%d-%02d" % (y, (y + 1) % 100) for y in range(2014, 2027)]
NU = 0.75


def load(lg):
    """list of (date, season, home, away, gh, ga), sorted by date"""
    al = json.loads((H / "aliases.json").read_text(encoding="utf-8")).get(lg, {}) if (H / "aliases.json").exists() else {}
    out = []
    for s in SEASONS:
        p = H / "data" / "of" / f"{s}_{lg}.1.json"
        if not p.exists():
            continue
        extra = H / "data" / f"fill_{s}_{lg}.json"           # "home|away" -> [gh, ga], from Wikipedia
        fill = json.loads(extra.read_text(encoding="utf-8")) if extra.exists() else {}
        for m in json.loads(p.read_text(encoding="utf-8"))["matches"]:
            sc = m.get("score")
            ft = sc.get("ft") if isinstance(sc, dict) else sc
            if not ft:
                ft = fill.get(m["team1"] + "|" + m["team2"])
            if not ft or not m.get("date"):
                continue
            t = [al.get(x, x) for x in (m["team1"], m["team2"])]
            out.append((dt.date.fromisoformat(m["date"]), s, t[0], t[1], ft[0], ft[1]))
    return sorted(out, key=lambda r: r[0])


def rate(ms, K=20, HOME=65, lg=""):
    """one record per match both of whose teams have at least 10 earlier matches"""
    R, N, recs, last380 = {}, {}, [], collections.deque(maxlen=380)
    teams = collections.defaultdict(set)
    for r in ms:
        teams[r[1]].update(r[2:4])
    cur = None
    i = 0
    while i < len(ms):
        j = i
        while j < len(ms) and ms[j][0] == ms[i][0]:
            j += 1
        day = ms[i:j]
        for s in sorted({r[1] for r in day}):
            if s != cur and (cur is None or s > cur):
                new = teams[s] - set(R)
                gone = set(R) - teams[s]
                start = sum(R[t] for t in gone) / len(gone) if gone else 1500.0
                for t in gone:
                    del R[t], N[t]
                for t in new:
                    R[t], N[t] = start, 0
                cur = s
        ch = collections.Counter()
        over = sum(last380) / len(last380) if len(last380) >= 100 else None
        for d, s, h, a, gh, ga in day:
            diff = R[h] - R[a] + HOME
            q = 10 ** (diff / 800)
            ph, pa = q / (q + 1 / q + NU), 1 / q / (q + 1 / q + NU)
            fav_home = ph >= pa
            p, won = (ph, gh > ga) if fav_home else (pa, ga > gh)
            if min(N[h], N[a]) >= 10:
                recs.append((d, lg, p, int(won), int(gh > ga), over, int(gh + ga > 2)))
            res = 1 if gh > ga else .5 if gh == ga else 0
            e = 1 / (1 + 10 ** (-diff / 400))
            ch[h] += K * (res - e)
            ch[a] -= K * (res - e)
        for r in day:
            N[r[2]] += 1
            N[r[3]] += 1
            last380.append(int(r[4] + r[5] > 2))
        for t, c in ch.items():
            R[t] += c
        i = j
    return recs


def quarters(recs, need=100):
    g = collections.defaultdict(list)
    for r in recs:
        g[f"{r[0].year}Q{(r[0].month - 1) // 3 + 1}"].append(r)
    out = {}
    for q, v in sorted(g.items()):
        if len(v) < need:
            continue
        mean = lambda x: 100 * sum(x) / len(x)
        ov = [r for r in v if r[5] is not None]
        st = [r for r in v if r[2] >= .5]
        F = mean([r[2] - r[3] for r in v])
        G = mean([r[5] - r[6] for r in ov]) if ov else None
        out[q] = dict(n=len(v), F=F, V1=(F + G) / 2 if G is not None else None, V2=mean([1 - r[3] / r[2] for r in v]),
                      V3=mean([r[2] - r[3] for r in st]) if st else None, B4=-mean([r[3] for r in v]), B5=-mean([r[4] for r in v]))
    return out


def build(K=20, HOME=65, leagues=LG):
    recs = []
    for lg in leagues:
        recs += rate(load(lg), K, HOME, lg)
    return quarters(recs, 100 if len(leagues) == 5 else 80)


if __name__ == "__main__":
    q = build()
    with open(H / "data" / "signal.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["quarter", "n", "F", "V1", "V2", "V3", "B4", "B5"])
        for k, v in q.items():
            w.writerow([k, v["n"]] + ["" if v[c] is None else round(v[c], 4) for c in ("F", "V1", "V2", "V3", "B4", "B5")])
    print("quarters", len(q), "first", min(q), "last", max(q), "matches used", {k: v["n"] for k, v in q.items()})
