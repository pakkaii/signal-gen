"""local_files.sha256: fingerprints of the local tables and the raw files (not published here; the raw files are open at the source)."""
import glob, hashlib
P = sorted(p.replace("\\", "/") for q in ("data/*.csv", "data/make_inputs.py", "data/raw/*.zip", "data/q/*.pdf") for p in glob.glob(q))
with open("local_files.sha256", "w", newline="\n") as f:
    for p in P: f.write(hashlib.sha256(open(p, "rb").read()).hexdigest() + "  " + p + "\n")
print(len(P), "files")
