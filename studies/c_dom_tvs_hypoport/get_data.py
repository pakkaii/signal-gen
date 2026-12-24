"""Downloads the notices and results documents. Run: get_data.py dom | tvs | hypo | nbp | fx | list
One process per host. A file already saved is kept."""
import re, sys, html, net, urllib.parse as up
D = net.DATA
def links(k): return list(dict.fromkeys(up.unquote(html.unescape(x)).strip() for x in re.findall(r'href="([^"]+)"', open(D / f'{k}.html', encoding='utf-8', errors='replace').read())))
def safe(x): return re.sub(r'[^A-Za-z0-9._-]+', '_', x.split('/')[-1])[-110:]
def dom():
    J = [('dom_notice', x) for x in links('dom_events') if re.search(r'wst.{0,2}pna.{1,3}informacja.{1,3}o.{1,3}wynikach', x, re.I)]
    J += [('dom_report', x) for x in links('dom_quarterly') if '/file/' in x and re.search(r'kon|SSF', x) and not re.search(r'jedn|JSF|20(0[6-9]|10|11)', x)]
    J += [('dom_report', x) for x in links('dom_half') if '/file/' in x and re.search(r'kons|SSF|GK DD SA_Spraw.*finans|GK_Sprawozdaniefin|Skrocone_skonsolidowane', x) and not re.search(r'zarz|raport|Oswiad|20(0[6-9]|10|11)|6m09', x, re.I)]
    J += [('dom_report', x) for x in links('dom_annual') if '/file/' in x and re.search(r'(skons|SSF|sprawozdanie skons).*(201[2-9]|202\d).*pdf$|DOM_skons_12M2019', x, re.I) and not re.search(r'zarz|raport|Oswiad|opinia|badania|biegl', x, re.I)]
    return J
def tvs():
    T = [x for x in links('tvs_press') if re.search('press-release/', x, re.I)]
    i = next(k for k, x in enumerate(T) if 'may-2012' in x or 'may-12' in x); T = T[:i]
    bad = r'apache|hlx|ntorq|jupiter|radeon|scooty|bmw|racing|motosoul|xl|launch|norton|ronin|raider|iqube|king|campaign|appoint|award|rally|deming|csr|srinivasan|export-clocks|nations'
    return [('tvs', x) for x in T if re.search(r'sales|units|growth|revenue|profit|ebitda|momentum|highest|q[1-4]', x, re.I) and not re.search(bad, x, re.I)]
def hypo():
    H = [x for x in links('hypo_press') if '/uploads/' in x and x.lower().endswith('.pdf')]
    H = H[:next(k for k, x in enumerate(H) if '110118' in x or '20110118' in x)] + [x for x in H if '20180302-Hypoport-Insider' in x or '20170302_Hypoport-Insider' in x]
    return [('hypo', x) for x in dict.fromkeys(H) if re.search(r'kennz|transakt|umsatz|ergebnis|gesch.{1,4}ftsz|zahlen|erwartung|DRK|DrK|Prognose|Insider|Ad_Hoc|Vermittlungsvolumen|_TAV|Halbjahres', x, re.I) and not re.search(r'Neuer-|Kapitalerh|FIO|Versicherer', x)]
if __name__ == '__main__':
    w = sys.argv[1]
    if w == 'list':
        for f in (dom, tvs, hypo): J = f(); print(f.__name__, len(J)); print(*[f'  {a} {safe(x)[:95]}' for a, x in J], sep='\n')
        sys.exit()
    base = dict(dom='https://inwestor.domd.pl/', tvs='https://www.tvsmotor.com/', hypo='https://www.hypoport.de/')[w]
    for a, x in dict(dom=dom, tvs=tvs, hypo=hypo)[w]():
        dest = D / a / (safe(x) + ('' if x.lower().endswith('.pdf') else '.html')); u = up.quote(up.urljoin(base, x), safe=":/,;()[]=&?'")
        s, _, b = net.fetch(u, dest)
        if s != 200: print(s, u[:200], flush=True)
        if s in (401, 403, 418, 429): print('refused, stopping'); break
    print('done', w)
