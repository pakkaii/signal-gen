"""Prints the Enex sales passage and the release date line of each downloaded release, for reading by eye."""
import pathlib, re, subprocess, sys
D = pathlib.Path(__file__).resolve().parent / "data/rel"
for p in sorted(D.glob("*.pdf")):
    q = p.stem
    if len(sys.argv) > 1 and not (sys.argv[1] <= q <= sys.argv[2]): continue
    t = p.with_suffix(".txt")
    if not t.exists():
        subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(p), str(t)])
    s = t.read_text(encoding="utf-8", errors="replace"); L = s.splitlines()
    m = re.search(r"\((?:Santiago|SANTIAGO)[^)]{5,60}\)|\w+ \d{1,2}, 20\d\d\)", s)
    print("=====", q, len(s), "|", m.group(0) if m else "date?")
    for i, l in enumerate(L):
        if re.search(r"(?i)^\s*Enex\W*\d*\s*$|^\s*ENEX\s?\d*\s{5,}", l) and i > 150:
            print("\n".join(x[:150] for x in L[i:i + 11] if x.strip())); print("--")
    f = re.sub(r"\s+", " ", s)
    for m in re.finditer(r"(?i)(enex.s? (?:consolidated )?sales|consolidated sales of enex|ventas consolidadas de enex|enex.{0,40}revenue)[^.]{0,60}?(reached|amounted|alcanz|ascend).{0,420}", f):
        print(">>", m.group(0)); 
