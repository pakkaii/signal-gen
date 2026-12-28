"""Fingerprints of the local input tables -> inputs.sha256"""
import hashlib, pathlib
H = pathlib.Path(__file__).resolve().parent
(H / "inputs.sha256").write_text("\n".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  data/{p.name}" for p in sorted((H / "data").glob("*.csv"))) + "\n", encoding="utf8")
