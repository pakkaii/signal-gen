"""Runs the frozen scorer, unchanged, on company_alt.csv (see frozen_amendment.json)."""
import pathlib
p = pathlib.Path(__file__).resolve().parent / "score.py"
exec(compile(p.read_text(encoding="utf-8").replace('rd("company.csv")', 'rd("company_alt.csv")'), str(p), "exec"))
