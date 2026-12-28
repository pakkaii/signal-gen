"""Live forecast of Toho's revenue from film distribution, September to November 2026 (results on 14 January 2027). Rules: frozen_choices.json, score.py.

  python forecast_live.py --check          rebuilds the scored test, runs every counted quarter again with later figures hidden; must say "0 differ"
  python forecast_live.py 2026Q3FY         looks at Toho's news list, then saves the forecast, once; add --dry to work it out without saving
     --films 2026-11 VALUE GROWTH --printed YYYY-MM-DD    a corrected notice read by eye (million yen, printed growth in %); --cinemas: the other notice

MAIN = takings of the films x the cinema part's share of takings in the last four quarters + average of the rest in those quarters (the fixed formula M).
ONE_SHARE = takings x one share for the whole line (B1, the plainer form). HARDEST_SIMPLE = the forecast to beat, found in the review: half what is left of Toho's
yearly outlook, split evenly, half a year ago x growth of takings at Toho's own cinemas (its other notice). HARDEST_FIRST_SCORE = half what is left of the outlook,
split as in the last two years, half the average of this quarter in three years. In millions of yen."""
import json, datetime as dt, pathlib, re, sys
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "c_toho_cinema_profit")]
import score as s, net, toho_live as T
L, I, CUT = T.L, T.I, T.CUT; TABLES = (s.W0, s.D0, s.NEW); av = lambda a: sum(a) / len(a)


def columns(i, cut):
    """All forecasts of quarter i. Figures of quarter i and later (and last year's figures regrouped later) are taken out first."""
    old = [dict(t) for t in TABLES]
    for t, n in zip(TABLES, (i, i, i - 4)):
        for j in [j for j in t if j >= n]: del t[j]
    try:
        W = s.seen(i); o, one = s.ours(i, cut, W, True); f, gaps = s.rivals(i, cut, W, W)
        return dict(MAIN=o["M"], ONE_SHARE=o["B1"], HARDEST_SIMPLE=(f["C1"] + f["O2"]) / 2, HARDEST_FIRST_SCORE=f["O3&Y3"], YEAR_AGO=f["Y"]), [n for n in ("C1", "O2", "O3", "Y3", "Y") if n in gaps] + ["cinema part"] * one
    finally:
        for t, k in zip(TABLES, old): t.clear(); t.update(k)


def live(a):
    s.CN["2026-10"] = [T.october()]; T.typed(s.CN, a.cinemas, a.printed); T.typed(s.TK, a.films, a.printed)
    if s.months(I) != T.MONTHS or any(j not in t for t in (s.W0, s.D0) for j in range(I - 4, I)) or any(s.tak(j, CUT) is None for j in range(I - 4, I + 1)): sys.exit("the quarter does not fit the figures on file; nothing saved")
    used = [o for o in s.O if o[1] == 2027 and o[0] <= CUT and o[2]][-1][2]; cinemas = float([r for r in T.rd(T.V / "data/figures.csv") if (r["fy_end_feb"], r["quarter"]) == ("2026", "4")][0]["cinema_cum"])
    if T.outlook(cinemas, s.CW[I - 3])[1] != used: sys.exit("the yearly outlook on file is not the newest one; nothing saved")
    r, gaps = columns(I, CUT)
    if gaps: sys.exit(f"an input is missing for {gaps}; nothing saved")
    return r


def check():
    C = []
    for i in sorted(s.W0):
        if i not in s.REL or s.months(i)[0] < "2012-12" or any("2020-01" <= m <= "2023-12" for m in s.months(i)): continue
        C.append((i, s.W0[i], columns(i, s.REL[i] - dt.timedelta(days=5))[0]))
    q = av([c[1] for c in C]); miss = lambda k, own=True: round(100 * av([abs(f[k] - a) / (a if own else q) for _, a, f in C]), 2); won = lambda k, b, S=C: sum(abs(f[k] - a) < abs(f[b] - a) for _, a, f in S)
    text = (H / "out_first.txt").read_text(encoding="utf-8").split("SECOND LINE")[0]
    out = {m: v.split() for m, v in re.findall(r"^  (\d{4}-\d\d)\.\.\S+\s+counted\s+\S+\s+\S+\s+\d+\s+([+-]\S+\s+[+-]\S+\s+[+-]\S+)", text, re.M)}
    bad = sum(out[s.months(i)[0]] != [f"{(f[k] / a - 1) * 100:+.1f}" for k in ("MAIN", "ONE_SHARE", "HARDEST_FIRST_SCORE")] for i, a, f in C)
    h, g = "HARDEST_SIMPLE", "HARDEST_FIRST_SCORE"
    L.compare(dict(quarters=len(C), miss=miss("MAIN"), hardest_simple=miss(h), won=won("MAIN", h), won_last8=won("MAIN", h, C[-8:]), first_rival=miss(g), first_won=won("MAIN", g), first_last8=won("MAIN", g, C[-8:]), one_share=miss("ONE_SHARE"), one_share_won=won("ONE_SHARE", h),
                   one_share_last8=won("ONE_SHARE", h, C[-8:]), year_ago=miss("YEAR_AGO"), avg_miss=miss("MAIN", False), avg_hardest=miss(h, False), avg_first_rival=miss(g, False), october_growth=T.october()[2], printed_misses_not_met=bad, files_changed=T.changed(H)),
              dict(quarters=38, miss=12.45, hardest_simple=16.98, won=23, won_last8=5, first_rival=19.58, first_won=26, first_last8=6, one_share=13.48, one_share_won=22, one_share_last8=6, year_ago=25.93, avg_miss=12.56, avg_hardest=19.03, avg_first_rival=21.81, october_growth=json.load(open(pathlib.Path(__file__).resolve().parent / "data/live_check.json"))["october_growth"], printed_misses_not_met=0, files_changed=0))


def main():
    a = T.arguments(__doc__)
    if a.check: return check()
    T.gate(H, I in s.W0, (H,)); T.news(net, a.printed); T.finish(H, a, live(a), s.W0[I - 4])


if __name__ == "__main__": main()
