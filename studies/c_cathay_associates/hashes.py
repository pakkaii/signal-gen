import hashlib, pathlib
H = pathlib.Path(__file__).resolve().parent
F = [H / "data" / x for x in ("line.csv", "airchina.csv", "stake.csv", "eurofxref-hist.zip", "CMO-Historical-Data-Monthly.xlsx")] + sorted((H / "data/txt").glob("*results*.txt"))
(H / "local_files.sha256").write_text("".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(H).as_posix()}\n" for f in F), encoding="utf8", newline="\n")
