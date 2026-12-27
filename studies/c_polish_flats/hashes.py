"""local_files.sha256: fingerprints of the local tables (they hold press-copy counts, so the tables themselves are not published)."""
import glob, hashlib
with open("local_files.sha256", "w", newline="\n") as f:
    for p in sorted(p.replace("\\", "/") for p in glob.glob("data/*.csv") if "forecasts" not in p): f.write(hashlib.sha256(open(p, "rb").read()).hexdigest() + "  " + p + "\n")
