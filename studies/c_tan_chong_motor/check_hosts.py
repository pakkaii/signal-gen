"""Robots files of hosts that might carry the company's past reported revenue. No data pages opened."""
import net, sys
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
H = ['theedgemalaysia.com', 'www.thestar.com.my', 'www.klsescreener.com', 'klse.i3investor.com', 'www.malaysiastock.biz', 'www.bernama.com', 'www.nst.com.my', 'paultan.org', 'www.annualreports.com', 'www.insage.com.my', 'www.marc.com.my', 'www.freemalaysiatoday.com']
def f(h):
    s, hd, b = net.fetch(f'https://{h}/robots.txt'); return f'=== {h} {s}\n' + b[:1300].decode('utf8', 'replace')
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(f, H): print(r)
