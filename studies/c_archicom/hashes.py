"""local_files.sha256: fingerprints of the local tables and of the saved pages they were read from (the files themselves are not published)."""
import glob, hashlib
P = sorted(p.replace("\\", "/") for q in ("data/*.csv", "data/gpw/n_*.html", "data/gpw/p_*.html", "data/fin/*.html", "data/make_inputs.py") for p in glob.glob(q) if "forecasts" not in p)
with open("local_files.sha256", "w", newline="\n") as f:
    for p in P: f.write(hashlib.sha256(open(p, "rb").read()).hexdigest() + "  " + p + "\n")
print(len(P), "files")
