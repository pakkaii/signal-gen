"""Ironwood's results releases and guidance notices from its own investor site, addresses taken from its site map (saved by the scout).
One at a time, 10 s apart. Stops for good at the first refusal. The log keeps no headline, only the year and our own label."""
import re, sys
from net import fetch, DATA, HERE
SM = HERE.parent / "idea_scout/notes/round13/files/34_work/iw_sitemap.xml"
P = "https://investor.ironwoodpharma.com/press-releases/press-release-details/"
W = {"First": 1, "Second": 2, "Third": 3, "Fourth": 4}
def jobs():
    out = {}
    for u in re.findall(r"<loc>([^<]+)</loc>", SM.read_text(encoding="utf-8")):
        if not u.startswith(P) or "to-Host" in u: continue
        y = int(u[len(P):][:4]); t = u[len(P) + 5:]
        if y < 2016: continue
        m = re.search(r"(First|Second|Third|Fourth)-Quarter", t)
        if re.search(r"FY-20\d\d-Financial-Guidance", t): out[f"jan_{y}"] = u
        elif "Reiterates-Full-Year-2025" in t: out["apr_2025"] = u
        elif "Update-on-Impact-of-COVID" in t and not m: out["covid_2020"] = u
        elif m and re.search(r"Reports|Provides|Raises", t):
            q = W[m[1]]; out[f"iw_{y - 1 if q == 4 else y}Q{q}"] = u
    return out
if __name__ == "__main__":
    J = jobs(); print(len(J), sorted(J))
    if "--list" in sys.argv: sys.exit()
    for k in sorted(J):
        s, h, b = fetch(J[k], DATA / f"{k}.html", log_as="https://investor.ironwoodpharma.com/ (press release, saved as " + k + ")")
        print(k, s, len(b), flush=True)
        if s != 200: sys.exit("stopped: refusal or error")
