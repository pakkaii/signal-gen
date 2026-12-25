"""Downloads Internet Archive copies of MTR's patronage page for the weeks before results (July to mid-August, January to mid-March), to prove when each month was posted."""
import re, net
seen = set(); n = 0
rows = [l.split() for l in open(net.DATA / "cdx_new.txt", encoding="utf-8")]
want = [r for r in rows if r[2] in ("200", "-") and ("0701" <= r[0][4:8] <= "0815" or "0101" <= r[0][4:8] <= "0320")]
print(len(want), "copies", flush=True)
for ts, url, st, dg in want:
    s, h, b = net.fetch(f"https://web.archive.org/web/{ts}id_/{url}", net.DATA / "snaps" / f"{ts}.html")
    m = re.search(rb"MTR Patronage Figures for\s+(\w+\s+\d{4})", b or b"")
    print(ts, s, m[1].decode() if m else None, flush=True)
    if s in (429, 403): break
