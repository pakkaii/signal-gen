"""Prints from each saved report: the key-figures columns, the turnover row, sentences on turnover and fee shares."""
import glob, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from text import body
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob("data/cis/reports/*.html")):
    n = pathlib.Path(f).name
    if n < "2014": continue
    t = body(f); t = t[t.find("Report this content"):]; t = re.sub(r"\s*\n?\s*\|\s*\n?\s*", " | ", t)
    print("\n##", n)
    m = re.search(r"Liikevaihto,? \(?(MEUR|milj)", t)
    if m:
        k = max(t.rfind("avainlu", 0, m.start()), t.rfind("AVAINLU", 0, m.start()), m.start() - 700)
        print("  KEY:", re.sub(r"\s+", " ", re.sub(r"(\| )+", "| ", t[k:m.end() + 90]))[:560])
    m = re.search(r"Liikevaihto, 1\.000 euroa.{0,120}", t, re.S)
    if m: print("  EXACT:", re.sub(r"\s+", " ", re.sub(r"(\| )+", "| ", m[0])))
    for s in re.split(r"(?<=[a-zäö%)])\.\s|\n|(?<=\))\s", t):
        if re.search(r"[Ll]iikevaihto (?:kasvoi|laski|pieneni|nousi|oli|säilyi|jäi|väheni)|liikevaihdosta, \d|kvartaalin liikevaihto|perittyjen välitys", s): print("  -", s.strip()[:330])
