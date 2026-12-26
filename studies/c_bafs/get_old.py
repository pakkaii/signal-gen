"""get_old.py: the management reports for 2013 and 2014, from the links on the announcement list, and one financial statement file
to see what it holds. Two requests each: the viewer page names the file's place."""
import glob, html, pathlib, re, sys, urllib.parse as u
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from net import fetch, DATA
def get(h, d):
    if (DATA / d).exists(): return
    s, _, b = fetch(u.quote(h, safe=":/?=&%"))
    m = re.search(r'src="(https://hub\.optiwise\.io/storage/[^"]+)"', html.unescape(b.decode("utf-8", "replace")))
    print(s, d, "->", m and m[1], flush=True)
    if s != 200 or not m: (DATA / "t").mkdir(exist_ok=True); (DATA / "t" / "last_viewer.html").write_bytes(b); return
    s, _, b = fetch(u.quote(m[1], safe=":/?=&%"), DATA / d); print("  ", s, len(b), flush=True)
    if s in (401, 403, 429, 503): sys.exit("stopped: " + str(s))
if __name__ == "__main__":
    for f in sorted(glob.glob(str(DATA / "ann_201[2345]*.html"))):
        t = html.unescape(open(f, encoding="utf-8").read())
        for h, k in re.findall(r'<a[^>]*href="([^"]+)"[^>]*>(?:(?!</a>).){0,1500}?(Management Discussion and Analysis[^<]*)', t, flags=re.S):
            m = re.search(r"(Quarter (\d)|Yearly) Ending 31?0?-\w+-(\d{4})", k)
            if m and int(m[3]) <= 2014 and "optiwise" in h: get(h, f"mdna/old_{'fy' if m[2] is None else m[2] + 'q'}{m[3]}.pdf")
    t = html.unescape((DATA / "fs_2016.html").read_text(encoding="utf-8"))
    h = [x for x in re.findall(r'href="([^"]*FINANCIAL_STATEMENTS\.XLSX?)"', t)][-1]; get(h, "t/fs_try" + pathlib.Path(h).suffix.lower())
