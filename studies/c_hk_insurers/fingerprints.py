"""Writes fingerprints.csv: sha256 of every local file the score or the reading rests on."""
import csv, hashlib, pathlib
H = pathlib.Path(__file__).resolve().parent
with open(H / "fingerprints.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["file", "sha256"])
    for p in [H / "reported.csv", *(H / "data" / n for n in ("arms.csv", "peers.csv", "shares.csv", "web/wb_china_shares.json")), *sorted((H / "data" / "notices").glob("*.pdf")), *sorted((H / "data" / "results").glob("*.pdf")), *sorted((H / "data" / "peers").glob("*.pdf"))]:
        w.writerow([p.relative_to(H).as_posix(), hashlib.sha256(p.read_bytes()).hexdigest()])
