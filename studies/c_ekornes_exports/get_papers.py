"""Fetches the company's own reports named in its own list (ekornes.com, saved list page), one at a time, 10 s apart. Stops for good at the first refusal. Files stay in data/ (not tracked)."""
import pathlib, re, shutil, sys
import net
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; S = H / "../idea_scout/notes/round11/files/29_work"
s = (S / "ek_reports.html").read_text(encoding="utf8")
L = [u if u.startswith("http") else "https://ekornes.com" + u for u in re.findall(r'href="([^"]+\.pdf[^"]*)"', s)]
have = {"ek_q32026": "statementsq32026", "ek_q42024": "statementsq42024", "ek_q42016": "q4_2016_report", "ek_p42017": "q4-2017-presentasjon", "ek_q22025": "statementsq22025", "ek_q22024": "statementsq22024", "ek_q32008": "ekornes_q3_2008"}
def name(u):
    p = u.split("?")[0].split("/"); k = "A" if "annual-reports" in u or "aarsrapporter" in u else "P" if "presentasjoner" in u else "Q"
    return f"{k}_{p[-2] if p[-2].isdigit() else 'x'}_{p[-1]}"
def want(pat): return [u for u in dict.fromkeys(L) if re.search(pat, u)]
sets = {"core": r"kvartalsrapporter/201[5678]/|quarterly-reports-qm/(2019|2024|2025|2026)/", "mid": r"quarterly-reports-qm/202[0123]/", "pres": r"presentasjoner/201[5678]/",
        "year": r"annual-reports-qm/ekornes_qm_holding_group_annual_report_2025|annual_report_2018|annual-reports-qm/ekornesqm_annualreport2019|aarsrapport2017engelsk|annualreport_2016|annual_report_2015", "old": r"kvartalsrapporter/201[1234]/"}
if __name__ == "__main__":
    for a in sys.argv[1:]:
        for u in want(sets[a]):
            f = D / "papers" / name(u); f.parent.mkdir(parents=True, exist_ok=True)
            for k, v in have.items():
                if v in u and not f.exists(): shutil.copy(S / (k + ".pdf"), f); print("copied", f.name)
            st, h, b = net.fetch(u, f); print(st, len(b), f.name, flush=True)
            if st != 200: sys.exit("STOP: " + str(st))
