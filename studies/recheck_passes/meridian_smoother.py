"""Added 26 December 2026, night: Meridian against averages of the last 2 to 8 halves, the rival that lowered Contact Energy.
Offline. Prints averages and counts only.   python meridian_smoother.py > out_meridian_smoother.txt"""
import os, pathlib, sys
import numpy as np
H = pathlib.Path(__file__).resolve().parent; C = H.parent / 'c_meridian'
sys.dont_write_bytecode = True; sys.path.insert(0, str(C)); os.chdir(C)
import score as s
ps = list(s.counted); act = {p: s.rep[p][1] for p in ps}; ours = {p: abs(s.F[p]['MAIN'] / act[p] - 1) * 100 for p in ps}
def show(name, f):
    q = [p for p in ps if f.get(p)]; r = {p: abs(f[p] / act[p] - 1) * 100 for p in q}; w = [ours[p] < r[p] for p in q]
    print(f"{name:62s} n={len(q)}  rival {np.mean(list(r.values())):5.2f}%  ours {np.mean([ours[p] for p in q]):4.2f}%  won {sum(w)}, last 8 {sum(w[-8:])}")
for g in (False, True):
    for k in range(1, 9):
        f = {}
        for p in ps:
            fd = s.F[p]['_'][0]; v = [s.known(s.back(p, i), fd) for i in range(1, k + 1)]; v = [x for x in v if x]
            f[p] = (s.F[p].get('guidance') if g else None) or (np.mean(v) if len(v) >= min(k, 2) else None)
        show(f"average of the last {k} halves (those in print){', 2013 forecast put in' if g else ''}", f)
        if k in (4, 6):
            fm = {}
            for p in ps:
                fd = s.F[p]['_'][0]; v = [x for x in (s.known(s.back(p, i), fd) for i in range(1, k + 1)) if x]; fm[p] = (s.F[p].get('guidance') if g else None) or np.median(v)
            show(f"middle value of the last {k}{', 2013 forecast put in' if g else ''}", fm)
