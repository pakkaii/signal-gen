import hashlib, pathlib
D = pathlib.Path(__file__).resolve().parent / "data"
L = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(D).as_posix()}" for p in sorted(D.rglob("*")) if p.is_file() and p.suffix in (".csv", ".json", ".html") and p.name != "quartr_calls.csv"]
(D.parent / "local_files.sha256").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
print(len(L))
