"""explore.py: reads the customs zip files on disk and saves (a) Lyttelton export rows for coal (HS 2701) and confidential items, (b) coal by port. Prints labels and counts only, no tonnages."""
import zipfile, glob, csv, io, collections, os
S="../c_port_of_tauranga/data/statsnz/*_HS10_by_Country_by_Port.zip"
desc=collections.Counter(); out=[]; allconf=[]
for zp in sorted(glob.glob(S)):
    z=zipfile.ZipFile(zp)
    for info in z.infolist():
        if "Export" not in info.filename or not info.filename.lower().endswith(".csv"): continue
        with z.open(info) as fh:
            r=csv.DictReader(io.TextIOWrapper(fh,encoding="utf-8-sig",errors="replace"))
            if zp.endswith("2015_HS10_by_Country_by_Port.zip") and not out: print(r.fieldnames)
            for row in r:
                hs=row[r.fieldnames[1]]; d=row[r.fieldnames[2]]
                if hs.startswith("27") and "oal" in d or hs.startswith("2701") or hs.startswith("2702") or hs.startswith("2704") or "onfident" in d:
                    desc[(hs,d[:70])]+=1; out.append([row[k] for k in r.fieldnames])
                    hdr=r.fieldnames
with open("data/coal_conf_rows.csv","w",newline="",encoding="utf-8") as h:
    w=csv.writer(h); w.writerow(hdr); w.writerows(out)
for k,v in sorted(desc.items()): print(k,v)
