"""Shared by cosco.py, meridian.py and boeing.py: the two grades of RULES.md. Prints averages and counts only. Two identical forecasts are a tie, which is not a win."""
import numpy as np, pandas as pd

def grade(w, n, w8, a, b):
    if n < 12: return 'too few'
    if w / n >= .7 and w8 >= 5 and a < b: return 'worth building'
    return 'caution' if a <= .9 * b and w / n >= .5 else 'skip'

class Score:
    """E: miss of every forecast (rows = counted periods in order); lead: False where a forecast had no lead (counts as lost)"""
    def __init__(s, E, unit, lead=None, dec=2):
        s.E, s.unit, s.dec, s.hide = E, unit, dec, set(); s.lead = pd.Series(True, E.index) if lead is None else lead
        yr = E.index.str[:4].astype(int) - np.array([p.endswith('H1') for p in E.index]).astype(int); s.late = yr > 2023
    def rec(s, f, r, k=None, strict=True):
        e = s.E[[f, r]] if f != r else s.E[[f]]; e = e[e.notna().all(axis=1)]
        if k is not None: e = e[e.index.isin(k)]
        w = (e[r] - e[f] > 1e-6) & (s.lead[e.index] | (not strict)); return dict(n=len(e), w=int(w.sum()), w8=int(w[-8:].sum()), a=float(e[f].mean()), b=float(e[r].mean()), g=grade(int(w.sum()), len(e), int(w[-8:].sum()), e[f].mean(), e[r].mean()))
    def line(s, f, r):
        x = s.rec(f, r); m = lambda k, v, w=0: f"{v if k not in s.hide else 'private':>{w}{'' if k in s.hide else f'.{s.dec}f'}}"; t = f"{r:62s} n={x['n']:2d}  miss {m(r, x['b'], 9)}  {f} {m(f, x['a'])}  won {x['w']:2d}/{x['n']}, last 8 {x['w8']}  -> {x['g']}"
        return t + ('' if s.lead.all() else f"   (miss alone {s.rec(f, r, strict=False)['w']}, {s.rec(f, r, strict=False)['g']})")
    def hardest(s, R):
        full = [r for r in R if s.E[r].notna().all()]; return min(full, key=lambda r: s.E[r].mean())
    def views(s, f, r, title):
        i = s.E.index; print(f'\n{title}: {f}  against  {r}')
        if s.hide & {f, r}: x = s.rec(f, r); print(f"   won {x['w']} of {x['n']}, last 8 {x['w8']}  ->  {x['g']}   (misses not shown: the line could be worked back)"); return x['g']
        for n, k in (('all counted', i), ('last 8', i[-8:]), ('2024 on', i[s.late])):
            x = s.rec(f, r, k); g = x['g'] if n == 'all counted' else ''
            print(f"   {n:12s} miss {x['a']:.{s.dec}f} v {x['b']:.{s.dec}f} {s.unit}, won {x['w']} of {x['n']}" + ('' if s.lead.all() else f" (miss alone {s.rec(f, r, k, False)['w']})") + (f'  ->  {g}' if g else ''))
        d = s.E[r] - s.E[f]; c = s.E[[f, r]].notna().all(axis=1); L = [(p, round(float(d[p]), s.dec or None)) for p in i if c[p] and d[p] > 1e-6 and s.lead[p]]
        print('   lost:', ', '.join(p + ('' if d[p] <= 1e-6 else ' (closer, no lead)') for p in i if c[p] and not (d[p] > 1e-6 and s.lead[p])), '; narrowest wins:', sorted(L, key=lambda z: z[1])[:3])
        return s.rec(f, r)['g']
    def fragile(s, f, r, title):
        i = s.E.index; g = {p: s.rec(f, r, i.drop(p)) for p in i}; base = s.rec(f, r); bad = {p: x['g'] for p, x in g.items() if x['g'] != base['g']}
        flips = next(j for j in range(base['n'] + 1) if grade(base['w'] - j, base['n'], base['w8'] - j, base['a'], base['b']) != base['g']) if base['g'] != 'skip' else 0
        print(f"   {title}: leaving out any one period, grade stays '{base['g']}' in {len(g) - len(bad)} of {len(g)}" + (f'; changes for {bad}' if bad else '') + f"; wins {min(x['w'] for x in g.values())} to {max(x['w'] for x in g.values())} of {base['n'] - 1}" + (f'; wins that must flip to lose it: {flips}' if flips else ''))
        return not bad
    def rehard(s, f, R, title):
        """leave one out, with the hardest rival chosen again each time"""
        i = s.E.index; out = {}
        for p in i:
            T = Score(s.E.drop(p), s.unit, s.lead.drop(p), s.dec); out[p] = T.rec(f, T.hardest(R))['g']
        print(f'   {title}, hardest rival picked again each time:', {g: list(out.values()).count(g) for g in dict.fromkeys(out.values())})
    def report(s, main, short, nosig, info=()):
        print(f'\nA. FORECASTS WITHOUT THE SIGNAL ({s.unit})'); [print('  ', s.line(main, r)) for r in sorted(nosig, key=lambda r: s.E[r].mean())]
        print('\nB. SHORTER FORMS OF OUR FORMULA'); [print('  ', s.line(main, r)) for r in sorted(short, key=lambda r: s.E[r].mean())]
        if info: print('\nSwapped or added steps (shown, not graded)'); [print('  ', s.line(main, r)) for r in info]
        a, b = s.hardest(nosig), s.hardest(short); print('\nRESULT'); ga = s.views(main, a, 'Grade A'); gb = s.views(main, b, 'Grade B'); gc = s.views(b, a, 'Best shorter form')
        print('\nEvery shorter form against the hardest forecast without the signal'); [print('  ', s.line(r, a)) for r in sorted(short, key=lambda r: s.E[r].mean())]
        print('\nFRAGILITY'); s.fragile(main, a, 'grade A'); s.rehard(main, nosig, 'grade A'); s.fragile(main, b, 'grade B'); s.fragile(b, a, 'best shorter form')
        worse = lambda R, g: [r for r in R if ['worth building', 'caution', 'skip', 'too few'].index(s.rec(main, r)['g']) > ['worth building', 'caution', 'skip'].index(g)]
        print('   other rivals giving a lower grade: A', worse(nosig, ga), ' B', worse(short, gb))
        print(f"\nCASE: grade A = {ga}; grade B = {gb}; best shorter form without our extra step = {gc}  ->  " + ('pass is wrong' if ga != 'worth building' else 'confirmed' if gb == 'worth building' else 'signal works, extra steps do not earn their place'))
