"""Downloads the monthly sheets of new registrations (Infoleht) listed on the agency's page, one at a time, 10 s apart."""
import re, sys, html, pathlib, json
import net
b = (net.DATA / "stat.html").read_text(encoding="utf8")
out = {}
for h, t in re.findall(r'<a [^>]*href="([^"]+\.xlsx?)"[^>]*>(.*?)</a>', b, re.S):
    t = " ".join(re.sub("<[^>]+>", " ", html.unescape(t)).split())
    m = re.match(r"(?i)i?nfoleht\s*(\d\d)\s*(a|b)?\s*-\s*(20)?(\d\d)\b", t)
    if not m or m.group(2): continue
    k = f"20{m.group(4)}-{m.group(1)}"
    out.setdefault(k, []).append((h, t))
out = {k: v for k, v in sorted(out.items()) if k >= "2010-01"}
want = [f"{y}-{m:02d}" for y in range(2010, 2027) for m in range(1, 13) if f"{y}-{m:02d}" <= "2026-11"]
if "--list" in sys.argv:
    print("missing", [k for k in want if k not in out]); print({k: v for k, v in out.items() if len(v) > 1}); sys.exit()
for k in sorted(out, reverse=True):
    if k < (sys.argv[1] if len(sys.argv) > 1 else "2012-01"): continue
    h, t = sorted(out[k], key=lambda x: "uute" not in x[1])[0]
    s, hd, by = net.fetch("https://www.transpordiamet.ee" + h if h.startswith("/") else h, net.DATA / "sheets" / (k + pathlib.Path(h).suffix))
    print(k, s, len(by), hd.get("Last-Modified", hd.get("last-modified", "")), flush=True)
    if s != 200: print("STOP"); break
