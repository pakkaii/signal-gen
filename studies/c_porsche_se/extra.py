"""Extra looks made AFTER the first score. They change no verdict."""
import score as s
for a in ("share_only_goodwill", "plain_ratio_goodwill", "MAIN"):
    for b in ("last_quarter", "guidance", "plain_ratio", "share_only", "plain_ratio_goodwill", "share_only_goodwill"):
        if a != b: print(s.verdict(a, b))
r = [p for p in s.counted if p not in ("2025Q3", "2026Q3")]
for b in ("last_quarter", "plain_ratio", "share_only", "plain_ratio_goodwill"): print("without the two goodwill quarters:", s.verdict("MAIN", b, r), "|", s.verdict("share_only_goodwill", b, r))
for g in (.70, .75, .80):
    k = {p: s.G[p] for p in s.G}
    for p in s.G: s.G[p] = k[p] / .754 * g
    s.F.update({p: x for p in s.F for x in [s.forecast(p)]}); print("holding", g, s.verdict("MAIN", "share_only_goodwill")); s.G.update(k)
