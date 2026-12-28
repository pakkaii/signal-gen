"""local_files.sha256: fingerprints of the local tables and documents (they themselves are not published)."""
import glob, hashlib
P = sorted(p.replace("\\", "/") for q in ("data/barrels*.csv", "data/revenue.csv", "data/prices.csv", "data/plan.csv", "data/catalogue.json", "data/notes/*.pdf", "data/releases/*.pdf") for p in glob.glob(q))
with open("local_files.sha256", "w", newline="\n") as f:
    for p in P: f.write(hashlib.sha256(open(p, "rb").read()).hexdigest() + "  " + p + "\n")
print(len(P), "files")
