"""Month folders of Cogra's own sender number (122) in the French state's archive, then every Cogra file in them.
Stops for good at the first answer that is not 200 or 404. Usage: get_notices.py index SENDER/YYYY/MM ... | files NAME ..."""
import re, sys, net
B = "https://echanges.dila.gouv.fr/OPENDATA/AMF/"
net.GAP["echanges.dila.gouv.fr"] = 11
mode, args = sys.argv[1], sys.argv[2:]
for a in args:
    if mode == "index":
        s, h, b = net.fetch(B + a + "/", net.DATA / "idx" / (a.replace("/", "_") + ".html"))
        t = b.decode("utf-8", "replace")
        print(a, s, re.findall(r'href="(FC[^"]+)">[^<]*</a>\s*([\d-]+ [\d:]+)\s+(\S+)', t)[:int(sys.argv[0] and 60)], flush=True)
    else:
        s, h, b = net.fetch(B + a, net.DATA / "pdf" / a.split("/")[-1])
        print(a, s, len(b), flush=True)
    if s not in (200, 404):
        sys.exit("refusal or error, stopping: %s" % s)
