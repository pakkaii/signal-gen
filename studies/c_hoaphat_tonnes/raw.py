"""Sentences of saved notices that hold tonnes, digits showing (used only after the freeze; output not kept)."""
import sys,re; sys.stdout.reconfigure(encoding="utf-8")
from heads import body
for f in sys.argv[1:]:
    b=body(f); print("##",b[1],b[0])
    for x in b[2:]:
        for s in re.split(r"(?<=[^\d])\. |(?<=\d)\. (?=[A-ZĐ])",x):
            if re.search(r"tấn",s) and re.search(r"(?i)tháng|quý|năm|lũy kế",s): print("  -",s[:330])
