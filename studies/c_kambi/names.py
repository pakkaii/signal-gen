"""Team names per league and the seasons they appear in; match counts. No scores printed."""
import collections, json, pathlib
H = pathlib.Path(__file__).resolve().parent / "data" / "of"
al = json.loads((H.parent.parent / "aliases.json").read_text(encoding="utf-8")) if (H.parent.parent / "aliases.json").exists() else {}
for lg in ("en", "es", "de", "it", "fr"):
    n = collections.defaultdict(list)
    for p in sorted(H.glob(f"*_{lg}.1.json")):
        ms = json.loads(p.read_text(encoding="utf-8"))["matches"]
        sc = sum(1 for m in ms if m.get("score"))
        kinds = {type(m.get("score")).__name__ for m in ms}
        tm = {al.get(lg, {}).get(x, x) for m in ms for x in (m["team1"], m["team2"])}
        d = [m.get("date", "") for m in ms]
        dup = len(ms) - len({(m["team1"], m["team2"]) for m in ms})
        print(lg, p.name[:7], "matches", len(ms), "scored", sc, kinds, "teams", len(tm), min(d), max(d), "double", dup)
        for t in tm:
            n[t].append(p.name[2:4])
    print("   ", "; ".join(f"{t} {','.join(v)}" for t, v in sorted(n.items())))
