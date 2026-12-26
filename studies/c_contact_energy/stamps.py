"""Prints the saved stamp inside each PDF and the first dates printed in its text."""
import glob, re, subprocess, sys, zlib
sys.stdout.reconfigure(encoding="utf-8")
for f in sorted(glob.glob(f"data/{sys.argv[1]}/*.pdf")):
    b = open(f, "rb").read(); s = [b]
    for m in re.finditer(rb"stream\r?\n", b):
        e = b.find(b"endstream", m.end())
        if e - m.end() < 300000:
            try: s.append(zlib.decompressobj().decompress(b[m.end():e]))
            except Exception: pass
    st = sorted({x[1][:8].decode() for x in re.findall(rb"(CreationDate|ModDate)\s*\(D:([0-9]{8,14})", b" ".join(s))})
    t = subprocess.run(["pdftotext", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
    d = re.findall(r"\b\d{1,2} (?:January|February|March|July|August|September) 20\d\d", t)
    c = {}
    for x in d: c[x] = c.get(x, 0) + 1
    print(f[5:], st, list(c.items())[:7])
