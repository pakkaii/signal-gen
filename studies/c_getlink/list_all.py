"""Lists the store's folders for the months in which quarter-end traffic notices and revenue releases come out."""
from ls import ls
for y in range(2012, 2027):
    for m in ("01", "04", "07", "10"):
        r = ls(f"BWR/{y}/{m}/"); print(y, m, len(r) if isinstance(r, list) else r, flush=True)
