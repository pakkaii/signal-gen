"""Parse CD PROJEKT's own 'key financial data' workbook (downloaded by cdprojekt_get_data.py into data/cdprojekt/).
Prints, per sheet, the consolidated and CD PROJEKT RED segment sales lines with their period labels.
Writes data/cdprojekt/workbook_long.csv (sheet, block, period_label, segment, line, value)."""
import csv, re, sys, warnings
import openpyxl
warnings.simplefilter("ignore")
SRC = "data/cdprojekt/key_h1_2026.xlsx"
PER = re.compile(r"\d{2}\.\d{2}(\.\d{4})?\s*-\s*\d{2}\.\d{2}\.\d{4}")
wb = openpyxl.load_workbook(SRC, data_only=True)
out = []
for name in wb.sheetnames[1:]:
    rows = [list(r) for r in wb[name].iter_rows(values_only=True)]
    # consolidated block: first row whose label starts with 'Sales revenue'
    for i, r in enumerate(rows):
        if isinstance(r[0], str) and r[0].strip().lower().startswith("sales revenue"):
            hdr = None
            for k in range(i - 1, max(i - 4, -1), -1):
                if any(isinstance(c, str) and PER.search(c) for c in rows[k]):
                    hdr = rows[k]; break
            if hdr is None: break
            for j, c in enumerate(hdr):
                if isinstance(c, str) and PER.search(c):
                    for rr in rows[i:i + 5]:
                        lab = (rr[0] or "").strip() if isinstance(rr[0], str) else ""
                        if lab.lower().startswith(("sales", "revenues from sales")) and isinstance(rr[j], (int, float)):
                            out.append((name, "consolidated", c.strip(), "TOTAL", lab, rr[j]))
            break
    # segment block: first row that has a short 'CD PROJEKT RED' cell
    for i, r in enumerate(rows):
        cols = [j for j, c in enumerate(r) if isinstance(c, str) and c.strip() == "CD PROJEKT RED"]
        if not cols: continue
        nxt = [rows[k][0] for k in range(i + 1, min(i + 4, len(rows))) if isinstance(rows[k][0], str)]
        if not any(x.strip().lower().startswith("sales revenue") for x in nxt): continue
        # period labels: search up to 3 rows above
        labels = {}
        for k in range(i, max(i - 4, -1), -1):
            for j, c in enumerate(rows[k]):
                if isinstance(c, str) and PER.search(c):
                    labels.setdefault(j, c.strip())
        # all segment-name columns in this row
        segcols = [(j, c.strip()) for j, c in enumerate(r) if isinstance(c, str) and j >= 2 and c.strip() and not c.strip().startswith(("RACHUNEK","Skonsol"))]
        for j, seg in segcols:
            lj = max([x for x in labels if x <= j], default=None)
            plabel = labels[lj] if lj is not None else "?"
            for rr in rows[i + 1:i + 8]:
                lab = (rr[0] or "").strip() if isinstance(rr[0], str) else ""
                if lab.lower().startswith(("sales", "revenues from sales")) and j < len(rr) and isinstance(rr[j], (int, float)):
                    out.append((name, "segment", plabel, seg, lab, rr[j]))
        break
with open("data/cdprojekt/workbook_long.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["sheet", "block", "period_label", "segment", "line", "value"]); w.writerows(out)
print(len(out), "rows")
