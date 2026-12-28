"""From a yearly landing file keeps only: landing date, version date of the slip, sales body, slip type, plant, place and
country of landing, buyer's company number, species, state, use and weight. Nothing about persons or vessels is read.
Pelagic species or herring sales body only. Output data/ex_YEAR.parquet (local). Prints row counts, never weights."""
import sys
import zipfile
import pandas as pd
import pathlib
D = pathlib.Path(__file__).resolve().parent / "data"
C = {"Dokumenttype (kode)": "typ", "Dokument versjonstidspunkt": "ver", "Dokument versjonsnummer": "vno", "Salgslag (kode)": "lag", "Mottaker ID": "buyer",
     "Mottakernasjonalitet (kode)": "bnat", "Mottaksstasjon": "plant", "Landingskommune": "place", "Landingsnasjon (kode)": "land",
     "Fartøynasjonalitet (kode)": "vnat", "Fangstår": "cy", "Landingsdato": "date", "Art - FDIR (kode)": "sp", "Art - FDIR": "spn",
     "Art - hovedgruppe (kode)": "grp", "Art - hovedgruppe": "grpn", "Produkttilstand (kode)": "st", "Produkttilstand": "stn",
     "Anvendelse hovedgruppe (kode)": "use", "Anvendelse hovedgruppe": "usen", "Produktvekt": "pw", "Rundvekt": "rw"}
for y in sys.argv[1:]:
    out = D / f"ex_{y}.parquet"
    if out.exists():
        continue
    z = zipfile.ZipFile(D / "raw" / f"fangst_{y}.zip")
    parts, n = [], 0
    for c in pd.read_csv(z.open(z.namelist()[0]), sep=";", usecols=list(C), dtype=str, chunksize=300000, encoding="utf-8-sig"):
        c = c.rename(columns=C)
        n += len(c)
        c = c[(c.lag == "8") | c.grpn.fillna("").str.startswith("Pelagisk")]
        for k in ("pw", "rw"):
            c[k] = pd.to_numeric(c[k].str.replace(",", "."), errors="coerce").fillna(0)
        c["ver"] = c.ver.str[:10]
        keys = [k for k in C.values() if k not in ("pw", "rw")]
        parts.append(c.fillna({k: "" for k in keys}).groupby(keys, as_index=False)[["pw", "rw"]].sum())
    d = pd.concat(parts)
    d.to_parquet(out)
    print(y, "rows read", n, "kept", len(d), flush=True)
