"""Checks after the score. Views named in frozen_amendment.json plus a few sums. Run: python -X utf8 checks.py > checks_out.txt"""
import pathlib, statistics as st, datetime as dt
H = pathlib.Path(__file__).resolve().parent
SRC = (H / "score.py").read_text(encoding="utf8")
def load(src=SRC, fix=None):
    m = {"__name__": "x", "__file__": str(H / "score.py")}; exec(compile(src, "score.py", "exec"), m)
    if fix: fix(m)
    return m
def sub(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
AM = sub(sub(SRC, 'p = rev[done]["E"] / vol(done, "W")', 'pq = max(k for k in rev if k < q and split(k) and (vol(k, "W") or 0) >= 50); p = rev[pq]["E"] / vol(pq, "W")'),
         "(e / W[b] if b == 1 and split(k) else p)", "(e / W[b] if b == 1 and split(k) and W[b] >= 50 else p)")
def once(m): m["price"][:] = [("2019-05", "2022-02", 68., dt.date(2019, 5, 1)), ("2022-04", "2024-03", 150., dt.date(2022, 4, 1)), ("2024-04", "2026-03", 120., dt.date(2024, 4, 1)), ("2026-04", "2027-03", 110., dt.date(2026, 4, 1))]
def other(m): m["price"][:] = [x for x in m["price"] if not (x[0] == "2026-04" and x[2] == 120)]
def view(name, src, fix=None):
    m = load(src, fix); C = m["cases"](); print(f"\n================ {name}")
    V, hard = m["table"](C, "grade A", show=3); m["table"](C, "grade B", "short", show=12)
    b = [r for r in C if r["q"] not in m["SEEN"]]; m["table"](b, "blind quarters", show=1)
    print("  leaving one out:", [f"{m['qs'](r['q'])} -> {g}" for r in C for g in [m["table"]([x for x in C if x is not r], "", quiet=True)[0]] if g != V] or "never changes")
    print("  ours, miss by quarter:", ", ".join(f"{m['qs'](r['q'])} {r['main']/r['a']-1:+.1%}" for r in C)); return C, m
if __name__ == "__main__":
    F, m = view("frozen formula again", SRC)
    view("amended: idle plant", AM); view("price known at once, frozen formula", SRC, once); view("amended and price known at once", AM, once); view("other reading of 2026", SRC, other)
    print("\n================ how much of our miss sits in each line (frozen formula), million lei: gas, power, rest")
    # what each line was forecast to be against what it was, where the split was printed
    rev, note, qs = m["rev"], m["note"], m["qs"]
    for r in F:
        q = r["q"]; a, l = rev[q], rev[q - 1]
        if a["G"] is None or l["G"] is None: continue
        n = note[q]; g = l["G"] * n["V"][0] / n["V"][1]; e = l["E"] / n["W"][1] * n["W"][0]
        print(f"  {qs(q)}  gas before price step {(g - a['G'])/1e3:+7.0f}  power {(e - a['E'])/1e3:+7.0f}  rest {(l['R']-l['G']-l['E']-a['R']+a['G']+a['E'])/1e3:+7.0f}")
    print("\n================ thought of after the score: last quarter's revenue x gas sold, against the hardest forecast without the notice")
    for r in F: r["main"] = r["short"]["last quarter x gas sold"]
    m["table"](F, "plain form", show=1)
