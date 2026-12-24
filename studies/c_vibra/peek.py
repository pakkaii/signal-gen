"""Look at the layout of the regulator's zip files: headers, columns, names (no volumes printed)."""
import zipfile, sys, io, csv, collections
sys.stdout.reconfigure(encoding="utf-8")
for z in sys.argv[1:]:
    zf=zipfile.ZipFile(z)
    for i in zf.infolist():
        with zf.open(i) as f:
            raw=f.read(3000)
        for enc in ("utf-8-sig","latin1"):
            try: t=raw.decode(enc); break
            except UnicodeDecodeError: pass
        print("==",i.filename,i.date_time,enc); print("\n".join(t.splitlines()[:3]))
