"""Digits hidden: for every release, does the slide deck (or the figure table) print the lag amount, the gas-only line, the
yearly forecast of it, the oil and yen sensitivities? Counts lines only."""
import glob, re, subprocess
print("release  kind   lag lines | gas-only lines | 'forecast' pages with lag | sensitivity lines | assumption lines")
for f in sorted(glob.glob("data/og/*_slides.pdf") + glob.glob("data/og/*_detail.pdf")):
    t = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", f, "-"], capture_output=True).stdout.decode("utf-8", "replace")
    pages = t.split("\f")
    n = lambda p: len(re.findall(p, t))
    print(f[8:23], f"{n('時期ずれ差損益|スライド差損益|タイムラグ差損益'):3d} {n(r'個別.{0,3}ガス事業'):3d} {sum(1 for p in pages if re.search('見通し|⾒通し', p) and re.search('時期ずれ差|スライド差|タイムラグ差', p)):3d} {n('経常利益は.{0,30}変動する'):3d} {n('前提'):3d}  chars {len(t)}")
