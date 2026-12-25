"""INDEC release calendars (dates the price index came out) and the newest price report."""
import net
B = "https://www.indec.gob.ar/"
for y in (2018, 2019, 2024, 2025, 2026, 2027):
    for h in (1, 2):
        if (y, h) in ((2018, 1), (2027, 2)):
            continue
        s, _, b = net.fetch(f"{B}ftp/cuadros/publicaciones/calendario_{h}sem{y}.pdf", net.DATA / "indec" / f"cal_{y}_{h}.pdf")
        print(y, h, s, len(b), b[:4], flush=True)
s, _, b = net.fetch(B + "uploads/informesdeprensa/ipc_12_26B18011914A.pdf", net.DATA / "indec" / "ipc_2026_11.pdf")
print("ipc nov", s, len(b))
