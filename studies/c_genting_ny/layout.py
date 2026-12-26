"""layout.py FILE: sheets, sizes and text cells of a workbook; numbers are shown only as N, dates kept."""
import sys, openpyxl, datetime, zipfile, re
sys.stdout.reconfigure(encoding="utf-8")
z = zipfile.ZipFile(sys.argv[1]); print(re.findall(r"<dcterms:\w+[^>]*>([^<]+)", z.read("docProps/core.xml").decode("utf8", "replace")))
w = openpyxl.load_workbook(sys.argv[1], data_only=True)
n = int(sys.argv[2]) if len(sys.argv) > 2 else 14
for s in w.worksheets:
    print("##", s.title, s.dimensions, s.sheet_state)
    R = list(s.iter_rows(values_only=True))
    for i, r in enumerate(R):
        if i < n or i >= len(R) - 4:
            print(i + 1, [("N" if isinstance(c, (int, float)) else str(c)[:200]) for c in r if c is not None])
