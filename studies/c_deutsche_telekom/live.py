"""live.py: October to December 2026. T-Mobile's dollars are not out yet, so this gives the formula with one gap, and a stand-in."""
import csv, io, zipfile
from score import *
b = Book(rd(D / "figures.csv")); q = dt.date(2026, 12, 31); p1, p4, p5 = sh(q, -1), sh(q, -4), sh(q, -5)
z = zipfile.ZipFile(D / "eurofxref-hist-2026-12-23.zip"); r = [float(x["USD"]) for x in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())) if "2026-10-01" <= x["Date"] <= "2026-12-31"]
f = sum(r) / len(r); ratio = b.US[p1] / TE[p1]; rest = (b.G[p4] - b.US[p4]) * (b.G[p1] - b.US[p1]) / (b.Gc[p1] - b.USc[p1])
guess = T[p4] * T[p1] / T[p5]; g6 = b.US[p4] * FX[p4] * b.US[p1] * FX[p1] / (b.USc[p1] * FX[p5]) / f + rest
print(f"rate so far {f:.4f} ({len(r)} days), ratio {ratio:.4f}, rest of the group {rest:.0f} million euros")
print(f"T-Mobile a year ago {T[p4]:.0f}, latest yearly growth {T[p1]/T[p5]-1:.1%}, stand-in {guess:.0f} million dollars")
for t in (guess, 25000, 26000, 27000): print(f"  T-Mobile {t:.0f} million dollars -> United States {t/f*ratio:.0f}, group {t/f*ratio+rest:.0f} million euros")
print(f"each 100 million dollars = {100/f*ratio:.0f} million euros; R6 today {g6:.0f}")
