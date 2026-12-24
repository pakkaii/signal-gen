"""After the first score: how much do the inputs matter? Changes one input at a time and reruns the frozen score. Nothing here changes the verdict or the formula."""
import subprocess, sys, shutil, tempfile, pathlib, re, csv
H = pathlib.Path(__file__).resolve().parent
def run(name, edit=None, code=None):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        for f in 'score.py revenue.csv tonnes.csv prices.csv gst.csv fo_prices.csv'.split(): shutil.copy(H / f, t / f)
        if edit: fn, g = edit; rows = list(csv.DictReader(open(t / fn, encoding='utf8'))); rows = [r for r in (g(r) for r in rows) if r]; w = csv.DictWriter(open(t / fn, 'w', newline='', encoding='utf8'), rows[0].keys()); w.writeheader(); w.writerows(rows); w = None
        if code: s = (t / 'score.py').read_text(encoding='utf8'); assert code[0] in s; (t / 'score.py').write_text(s.replace(*code), encoding='utf8')
        o = subprocess.run([sys.executable, '-W', 'ignore', '-X', 'utf8', str(t / 'score.py')], capture_output=True, text=True, encoding='utf8'); assert o.returncode == 0, o.stderr[-500:]
        o = o.stdout
        for l in o.splitlines():
            if l.startswith('BAR') : print(f'{name:58}', l[:150])
def up(k, f): 
    def g(r): r[k] = str(float(r[k]) * f) if r[k] else r[k]; return r
    return g
run('as scored')
run('furnace oil 30% cheaper', code=("X['fo'] = np.where(", "X['fo'] = .7 * np.where("))
run('jet and other priced as diesel', code=("X['sko'] = X.sko.fillna(X.hsd)", "X['sko'] = X.hsd * 1190 / 1250"))
run('no sales tax taken out', code=("/ (1 + daily(G, k) / 100)", ""))
run('litres per tonne: petrol 1,330, diesel 1,210', code=("ms=1351, hsd=1190", "ms=1330, hsd=1210"))
def shift(r):
    if r['month'] in ('2019-03', '2019-12'): r['pso'] = str(float(r['pso']) * 1.05)
    return r
run('March and December 2019 tonnes 5% higher', ('tonnes.csv', shift))
def coarse(r): r['pso'] = str(round(float(r['pso']) / 50) * 50); return r
run('PSO tonnes rounded to 0.05 million', ('tonnes.csv', coarse))
run('without the two rebuilt 2019 quarters', ('tonnes.csv', lambda r: r if r['month'] > '2020' else None))
