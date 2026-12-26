"""Prints only the outlook wording of the saved releases. Any sentence outside the outlook section, and any table, stays unread."""
import re, html, csv, sys
import net
def text(i):
    t=(net.DATA/"ir"/f"r{i}.html").read_text(encoding="utf-8",errors="replace")
    t=re.sub(r"<script.*?</script>|<style.*?</style>","",t,flags=re.S)
    t=re.sub(r"</?(p|br|div|li|tr|h\d)[^>]*>","\n",t)
    return re.sub(r"\n\s*\n+","\n",html.unescape(re.sub(r"<[^>]+>"," ",t)))
if __name__=="__main__":
    kinds=sys.argv[1].split(",")
    for r in csv.DictReader(open("releases_wanted.csv",encoding="utf-8")):
        if r["kind"] not in kinds or not (net.DATA/"ir"/f"r{r['id']}.html").exists(): continue
        L=[re.sub(r"\s+"," ",x).strip() for x in text(r["id"]).split("\n")]
        print("==",r["id"],r["date"],r["kind"])
        for x in L:
            if len(x)<40: continue
            for s in re.split(r"(?<=[a-z\)%0-9])\.\s+(?=[A-Z\"“])",x):
                if re.search(r"net sales",s,re.I) and re.search(r"outlook|guidance|expected to|expects|range|anticipat|estimate|forecast",s,re.I): print("  N",s[:420])
                elif re.search(r"average snowfall|normal snowfall|snowfall levels",s,re.I) and re.search(r"outlook|assum|expect|guidance",s,re.I): print("  s",re.sub(r"\d","#",s)[:300])
