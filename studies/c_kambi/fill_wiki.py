"""Scores missing in the 2026-27 files, July to September 2026, from Wikipedia's results grids, joined by team names. Prints names and counts, no scores."""
import difflib, html, json, pathlib, re
H = pathlib.Path(__file__).resolve().parent
NM = json.loads((H / "wiki_names.json").read_text(encoding="utf-8")) if (H / "wiki_names.json").exists() else {}
for lg in ("en", "es", "de", "it", "fr"):
    t = (H / "data" / "wiki" / f"{lg}.html").read_text(encoding="utf-8")
    i = re.search(r"Home\s*(?:<[^>]*>|&#\d+;|\s)*\\", t).start()
    tab = t[t.rfind("<table", 0, i):t.find("</table>", i)]
    rows = [[html.unescape(re.sub(r"<(style|sup).*?</\1>|<[^>]+>", "", x, flags=re.S)).strip() for x in re.findall(r"(?s)<t[hd].*?</t[hd]>", r)] for r in re.findall(r"(?s)<tr.*?</tr>", tab)[1:]]
    rows = [r for r in rows if len(r) > 10]
    teams = [r[0] for r in rows]
    ms = json.loads((H / "data" / "of" / f"2026-27_{lg}.1.json").read_text(encoding="utf-8"))["matches"]
    ft = sorted({m["team1"] for m in ms})
    mp = {}
    for w in teams:
        mp[w] = NM.get(lg, {}).get(w) or (difflib.get_close_matches(w, ft, 1, .5) or [None])[0]
    print(lg, len(teams), "teams;", "one to one" if len(set(mp.values())) == len(ft) and None not in mp.values() else "CHECK", "")
    g = {}
    for r in rows:
        for j, c in enumerate(r[1:]):
            k = re.match(r"^(\d+)–(\d+)", c)
            if k and j < len(teams):
                g[(mp[r[0]], mp[teams[j]])] = [int(k[1]), int(k[2])]
    has = {(m["team1"], m["team2"]): m["score"]["ft"] if isinstance(m["score"], dict) else m["score"] for m in ms if m.get("score")}
    bad = [k for k in has if k in g and g[k] != has[k]]
    need = [m for m in ms if m.get("date", "9") <= "2026-09-30" and (m["team1"], m["team2"]) not in has]
    fill = {m["team1"] + "|" + m["team2"]: g[(m["team1"], m["team2"])] for m in need if (m["team1"], m["team2"]) in g}
    (H / "data" / f"fill_2026-27_{lg}.json").write_text(json.dumps(fill, ensure_ascii=False), encoding="utf-8")
    print("  file has", len(has), "scores, last", max((m["date"] for m in ms if (m["team1"], m["team2"]) in has), default=None), "| also on Wikipedia", sum(k in g for k in has), "differing", len(bad), "| due by 30 Sep without score", len(need), "filled", len(fill), "| grid", len(g))
