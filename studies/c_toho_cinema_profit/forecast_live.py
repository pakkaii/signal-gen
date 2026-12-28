"""Live forecast of the operating profit of Toho's cinemas, September to November 2026 (results on 14 January 2027). Rules: frozen_choices.json, score.py.

  python forecast_live.py --check          rebuilds the scored test, runs every counted quarter again with later figures hidden; must say "0 differ"
  python forecast_live.py 2026Q3FY         looks at Toho's news list, then saves the forecast, once; add --dry to work it out without saving
     --cinemas 2026-11 VALUE GROWTH --printed YYYY-MM-DD    a corrected notice read by eye (million yen, printed growth in %); --films: the other notice

MAIN = profit a year ago + 0.40 x (forecast revenue - revenue a year ago) - 2% of last year's fixed costs (the fixed formula M).
HARDEST_SIMPLE = the forecast to beat, found in the review: half the average of this quarter in three years, half MAIN's own profit step fed with last year's
revenue x (1 + half the growth in Toho's other notice, the films it distributes). HARDEST_FIRST_SCORE = half a year ago, half the profit step fed with Toho's
yearly cinema revenue outlook x this quarter's usual share. LEARNT_SHARE = side version S3: share and drift learnt from earlier results. In millions of yen."""
import json, csv, datetime as dt, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import toho_live as T, net, score as s
L, I, CUT = T.L, T.I, T.CUT; TABLES = (s.P, s.R, s.G, s.FS); av = lambda a: sum(a) / len(a)


def columns(i, cut):
    """All forecasts of quarter i. Figures of quarter i and later are taken out first, so none can leak in."""
    old = [dict(t) for t in TABLES]
    for t in TABLES:
        for j in [j for j in t if j >= i]: del t[j]
    s.R[i] = float("nan")                                    # score.py also prints its step on the later revenue (REAL), which is not a forecast
    try:
        o = s.ours(i, cut); f, gaps = s.rivals(i, cut); r, gone = s.rev.rivals(i, cut, s.R, 0)
        out = dict(MAIN=o["M"], HARDEST_SIMPLE=(s.step(i, r["D2"]) + f["Y3"]) / 2, HARDEST_FIRST_SCORE=f["OS3*k&Y"], LEARNT_SHARE=o["S3"], YEAR_AGO=f["Y"])
        return out, [n for n in ("OS3*k", "Y3", "Y") if n in gaps] + [n for n in ("D2",) if n in gone], s.rev.ours(i, cut)["M"]
    finally:
        for t, k in zip(TABLES, old): t.clear(); t.update(k)


def live(a):
    s.TK["2026-10"] = [T.october()]; T.typed(s.TK, a.cinemas, a.printed); T.typed(s.rev.DT, a.films, a.printed)
    if s.months(I) != T.MONTHS or any(j not in t for t in (s.P, s.R, s.G) for j in range(I - 12, I)): sys.exit("the quarter does not fit the figures on file; nothing saved")
    used = sorted(o for o in s.rev.O if o[1] == 2027 and o[0] <= CUT and o[3])[-1][3]
    if T.outlook(s.rev.CUM[I - 3][0], s.rev.CUM[I - 3][1])[0] != used: sys.exit("the yearly outlook on file is not the newest one; nothing saved")
    r, gaps, revenue = columns(I, CUT); row = [x for x in T.rd(T.V / "live_forecasts.csv") if x["period"] == T.PERIOD]
    if gaps: sys.exit(f"an input is missing for {gaps}; nothing saved")
    if not a.cinemas and abs(revenue - float(row[0]["MAIN"])) > .01: sys.exit("the revenue forecast differs from the one saved in the cinema revenue study; nothing saved")
    return r


def check():
    C = []
    for i in sorted(s.R):
        if s.REL.get(i) is None or any(j not in s.P or j not in s.R for j in (i, i - 1, i - 4)) or any("2020-01" <= m <= "2023-12" for m in s.months(i)): continue
        cut = s.REL[i] - dt.timedelta(days=5)
        if s.tak(s.TK, i, cut): C.append((i, s.P[i], columns(i, cut)[0]))
    q = av([c[1] for c in C]); S2 = [c for c in C if c[1] >= .2 * q]
    miss = lambda S, k, own=False: round(100 * av([abs(f[k] - a) / (a if own else q) for _, a, f in S]), 1); won = lambda S, k, b: sum(abs(f[k] - a) < abs(f[b] - a) for _, a, f in S)
    out = dict(re.findall(r"^(\d{4}-\d\d)\.\.\S+\s+counted\s+\d+\s+(\S+\s+\S+)", (H / "out_first.txt").read_text(encoding="utf-8").split("quarter            kind")[1], re.M))
    bad = sum(out[s.months(i)[0]].split() != [f"{100 * (f[k] - a) / q:+.0f}" for k in ("MAIN", "HARDEST_FIRST_SCORE")] for i, a, f in C)
    h, g = "HARDEST_SIMPLE", "HARDEST_FIRST_SCORE"
    L.compare(dict(quarters=len(C), quarters_second_measure=len(S2), miss=miss(C, "MAIN"), hardest_simple=miss(C, h), won=won(C, "MAIN", h), won_last8=won(C[-8:], "MAIN", h), first_rival=miss(C, g), first_won=won(C, "MAIN", g), first_last8=won(C[-8:], "MAIN", g),
                   learnt=miss(C, "LEARNT_SHARE"), learnt_against_first=won(C, "LEARNT_SHARE", g), year_ago=miss(C, "YEAR_AGO"), own_miss=miss(S2, "MAIN", True), own_first_rival=miss(S2, g, True), october_growth=T.october()[2], printed_misses_not_met=bad, files_changed=T.changed(H) + T.changed(T.V)),
              dict(quarters=38, quarters_second_measure=36, miss=12.6, hardest_simple=25.6, won=25, won_last8=5, first_rival=28.5, first_won=23, first_last8=6, learnt=11.4, learnt_against_first=27, year_ago=34.6, own_miss=16.7, own_first_rival=29.7, october_growth=json.load(open(pathlib.Path(__file__).resolve().parent / "data/live_check.json"))["october_growth"], printed_misses_not_met=0, files_changed=0))


def main():
    a = T.arguments(__doc__)
    if a.check: return check()
    T.gate(H, I in s.P, (H, T.V)); T.news(net, a.printed); T.finish(H, a, live(a), s.P[I - 4])


if __name__ == "__main__": main()
