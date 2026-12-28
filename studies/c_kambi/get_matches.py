"""openfootball league files (public domain). Files the scout already has are copied, not asked for again. Stops at the first refusal; 404 = file does not exist."""
import pathlib, shutil, sys
import net
H = pathlib.Path(__file__).resolve().parent
OF = H / "data" / "of"
OLD = H.parent / "idea_scout" / "notes" / "round13" / "files"
OF.mkdir(parents=True, exist_ok=True)
have = {"2015-16_en": "44_work/of_1516_en.json", "2025-26_en": "44_work/of_2526_en.json"}
for y in range(2014, 2027):
    s = "%d-%02d" % (y, (y + 1) % 100)
    for lg in ("en", "es", "de", "it", "fr"):
        dest = OF / f"{s}_{lg}.1.json"
        old = OLD / have.get(f"{s}_{lg}", f"44_work/of_{s}_{lg}.1.json")
        if y < 2026 and old.exists() and not dest.exists():
            shutil.copy(old, dest)
            print(s, lg, "copied"); continue
        st, h, b = net.fetch(f"https://raw.githubusercontent.com/openfootball/football.json/master/{s}/{lg}.1.json", dest)
        print(s, lg, st, len(b), flush=True)
        if st not in (200, 404):
            sys.exit("STOP")
