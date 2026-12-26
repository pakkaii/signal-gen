"""Writes releases_wanted.csv: November and February/March results releases, the January 2013, April 2023 and
January 2024 early notices, the August 2012 release, and the first releases of the short training years."""
import subprocess, sys, csv, contextlib, io, runpy
ns=None
with contextlib.redirect_stdout(io.StringIO()): ns=runpy.run_path("titles.py")
rows=ns["rows"]
ids={"166":"nov","114":"nov","101":"nov","86":"nov","70":"nov","57":"nov","45":"nov","31":"nov","32":"nov","13":"nov","181":"nov","195":"nov","207":"nov","222":"nov","239":"nov","250":"nov",
"160":"feb","135":"feb","123":"feb","109":"feb","95":"feb","82":"feb","66":"feb","54":"feb","42":"feb","26":"feb","10":"feb","184":"feb","198":"feb","211":"feb","226":"feb","242":"feb",
"126":"early","200":"early","209":"early","129":"aug","156":"may","133":"may","52":"may","120":"deal","100":"deal","98":"deal","77":"deal","76":"deal","238":"deal"}
w=csv.writer(open("releases_wanted.csv","w",newline="",encoding="utf-8")); w.writerow(["id","date","kind","title","url"])
for k in sorted(ids,key=int): w.writerow([k,rows[k][0],ids[k],rows[k][1],rows[k][2]])
